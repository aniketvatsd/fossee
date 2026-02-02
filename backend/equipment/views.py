"""
API views for Chemical Equipment Parameter Visualizer.
"""
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.core.cache import cache
from django.http import HttpResponse

from .models import Dataset
from .serializers import (
    DatasetSerializer, DatasetListSerializer, 
    DatasetSummarySerializer, FileUploadSerializer
)
from .utils import parse_csv_file, compute_analytics
from .pdf_generator import generate_pdf_report


class HealthView(APIView):
    """
    GET /api/health/
    Health check for load balancers and monitoring. No auth required.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            'status': 'ok',
            'service': 'chemical-equipment-visualizer',
            'version': '1.0',
        })


class LoginView(APIView):
    """
    POST /api/auth/login/
    Authenticate user and return token.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response(
                {'error': 'Username and password are required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            return Response(
                {'error': 'Invalid credentials.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {'error': 'User account is disabled.'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Get or create token
        token, created = Token.objects.get_or_create(user=user)
        
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email or '',
            }
        })


class GuestLoginView(APIView):
    """
    POST /api/auth/guest/
    Create a temporary guest user and return token. No signup required.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        import uuid
        username = f"guest_{uuid.uuid4().hex[:12]}"
        password = User.objects.make_random_password(length=32)
        user = User.objects.create_user(username=username, password=password, email='')
        user.is_staff = False
        user.is_superuser = False
        user.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': username,
                'email': '',
            }
        })


class GoogleLoginView(APIView):
    """
    POST /api/auth/google/
    Authenticate with Google ID token. Creates user if first sign-in.
    """
    permission_classes = [AllowAny]
    parser_classes = [JSONParser]

    def post(self, request):
        credential = request.data.get('credential')
        if not credential:
            return Response({'error': 'Google credential is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            from google.oauth2 import id_token
            from google.auth.transport import requests as google_requests
        except ImportError:
            return Response(
                {'error': 'Google Sign-In is not configured. Install google-auth and set GOOGLE_CLIENT_ID.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        import os
        client_id = os.environ.get('GOOGLE_CLIENT_ID')
        if not client_id:
            return Response(
                {'error': 'Google Sign-In is not configured. Set GOOGLE_CLIENT_ID.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )

        try:
            idinfo = id_token.verify_oauth2_token(credential, google_requests.Request(), client_id)
            email = idinfo.get('email', '')
            name = idinfo.get('name', '') or idinfo.get('given_name', '') or 'User'
            sub = idinfo.get('sub', '')
        except Exception as e:
            return Response({'error': 'Invalid Google credential.'}, status=status.HTTP_401_UNAUTHORIZED)

        username = f"google_{sub[:20]}" if sub else f"google_{email.replace('@', '_')[:30]}"
        user, created = User.objects.get_or_create(
            username=username,
            defaults={'email': email or '', 'first_name': name[:30] if name else ''}
        )
        if not created and email:
            user.email = email
            user.first_name = name[:30] if name else user.first_name
            user.save(update_fields=['email', 'first_name'])

        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.get_full_name() or user.username,
                'email': user.email or '',
            }
        })


class UploadView(APIView):
    """
    POST /api/upload/
    Upload and process CSV file.
    """
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request):
        try:
            serializer = FileUploadSerializer(data=request.data)
            
            if not serializer.is_valid():
                errors = serializer.errors
                # Flatten to a single error message for consistent API response
                if 'file' in errors:
                    file_errors = errors['file']
                    msg = file_errors[0] if isinstance(file_errors, list) else str(file_errors)
                else:
                    msg = str(errors)
                return Response(
                    {'error': msg},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            uploaded_file = serializer.validated_data['file']
            file_content = uploaded_file.read()
            
            # Parse and validate CSV
            success, error_msg, df = parse_csv_file(file_content)
            
            if not success:
                return Response(
                    {'error': error_msg},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Compute analytics
            analytics = compute_analytics(df)
            
            # Create dataset record
            dataset = Dataset.objects.create(
                filename=uploaded_file.name,
                total_equipment=analytics['total_equipment'],
                avg_flowrate=analytics['avg_flowrate'],
                avg_pressure=analytics['avg_pressure'],
                avg_temperature=analytics['avg_temperature'],
                equipment_distribution=analytics['equipment_distribution'],
                equipment_data=analytics['equipment_data'],
            )
            
            # Invalidate cache
            cache.delete(f'dataset_summary_{dataset.id}')
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response({
            'message': 'File uploaded successfully.',
            'dataset': DatasetSerializer(dataset).data
        }, status=status.HTTP_201_CREATED)


class SummaryView(APIView):
    """
    GET /api/summary/?dataset_id=<uuid>
    Get analytics summary for a dataset.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        dataset_id = request.query_params.get('dataset_id')
        
        if not dataset_id:
            # Return latest dataset
            dataset = Dataset.objects.first()
            if not dataset:
                return Response(
                    {'error': 'No datasets available.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Try to get from cache
            cache_key = f'dataset_summary_{dataset_id}'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return Response(cached_data)
            
            try:
                dataset = Dataset.objects.get(id=dataset_id)
            except Dataset.DoesNotExist:
                return Response(
                    {'error': 'Dataset not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception:
                return Response(
                    {'error': 'Invalid dataset ID format.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        serializer = DatasetSummarySerializer(dataset)
        response_data = serializer.data
        
        # Cache for 5 minutes
        cache.set(f'dataset_summary_{dataset.id}', response_data, 300)
        
        return Response(response_data)


class HistoryView(APIView):
    """
    GET /api/history/
    Get list of last 5 uploaded datasets.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        datasets = Dataset.objects.all()[:5]
        serializer = DatasetListSerializer(datasets, many=True)
        return Response({
            'datasets': serializer.data,
            'count': len(serializer.data)
        })


class ReportView(APIView):
    """
    GET /api/report/?dataset_id=<uuid>
    Generate and download PDF report.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        dataset_id = request.query_params.get('dataset_id')
        
        if not dataset_id:
            # Use latest dataset
            dataset = Dataset.objects.first()
            if not dataset:
                return Response(
                    {'error': 'No datasets available.'},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            try:
                dataset = Dataset.objects.get(id=dataset_id)
            except Dataset.DoesNotExist:
                return Response(
                    {'error': 'Dataset not found.'},
                    status=status.HTTP_404_NOT_FOUND
                )
            except Exception:
                return Response(
                    {'error': 'Invalid dataset ID format.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Generate PDF
        pdf_buffer = generate_pdf_report(dataset)
        
        # Create response
        response = HttpResponse(pdf_buffer.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="equipment_report_{dataset.id}.pdf"'
        
        return response
