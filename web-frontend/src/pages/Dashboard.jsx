/**
 * Dashboard Page Component
 * Main dashboard with KPI cards, charts, upload modal, and history
 */
import { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import { datasetAPI } from '../services/api';
import KPICard from '../components/KPICard';
import { EquipmentDistributionChart, ParametersLineChart, EquipmentTypeDoughnut } from '../components/Charts';
import UploadModal from '../components/UploadModal';
import HistoryPanel from '../components/HistoryPanel';
import ThemeToggle from '../components/ThemeToggle';
import SkeletonCard from '../components/SkeletonCard';
import ChartSkeleton from '../components/ChartSkeleton';
import EmptyState from '../components/EmptyState';
import toast from 'react-hot-toast';
import {
    FiActivity,
    FiUploadCloud,
    FiLogOut,
    FiDownload,
    FiFileText,
    FiBox,
    FiDroplet,
    FiThermometer,
    FiTrendingUp,
    FiRefreshCw,
} from 'react-icons/fi';

const Dashboard = () => {
    const { user, logout } = useAuth();
    const [summary, setSummary] = useState(null);
    const [history, setHistory] = useState([]);
    const [selectedDatasetId, setSelectedDatasetId] = useState(null);
    const [loading, setLoading] = useState(true);
    const [historyLoading, setHistoryLoading] = useState(true);
    const [refreshing, setRefreshing] = useState(false);
    const [uploadModalOpen, setUploadModalOpen] = useState(false);
    const [downloadingPdf, setDownloadingPdf] = useState(false);

    // Fetch data on mount
    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);
        setHistoryLoading(true);

        try {
            // Fetch history first
            const historyData = await datasetAPI.getHistory();
            setHistory(historyData.datasets || []);
            setHistoryLoading(false);

            // Fetch latest summary
            if (historyData.datasets?.length > 0) {
                const latestId = historyData.datasets[0].id;
                setSelectedDatasetId(latestId);
                const summaryData = await datasetAPI.getSummary(latestId);
                setSummary(summaryData);
            }
        } catch (error) {
            console.error('Error fetching data:', error);
            if (error.response?.status === 404) {
                // No datasets yet — expected, no toast
            } else if (error.apiUnreachable) {
                toast.error(error.message || 'Cannot connect to API. Is the backend running?');
            } else {
                toast.error('Failed to load data');
            }
        } finally {
            setLoading(false);
            setHistoryLoading(false);
        }
    };

    const handleRefresh = async () => {
        setRefreshing(true);
        await fetchData();
        setRefreshing(false);
        toast.success('Data refreshed');
    };

    const handleDatasetSelect = async (datasetId) => {
        if (datasetId === selectedDatasetId) return;

        setSelectedDatasetId(datasetId);
        setLoading(true);

        try {
            const summaryData = await datasetAPI.getSummary(datasetId);
            setSummary(summaryData);
        } catch (error) {
            toast.error('Failed to load dataset');
        } finally {
            setLoading(false);
        }
    };

    const handleUploadSuccess = (dataset) => {
        // Add to history and select
        setHistory((prev) => [dataset, ...prev].slice(0, 5));
        setSelectedDatasetId(dataset.id);
        setSummary(dataset);
    };

    const handleDownloadPdf = async () => {
        if (!selectedDatasetId) {
            toast.error('No dataset selected');
            return;
        }
        setDownloadingPdf(true);
        try {
            await datasetAPI.downloadReport(selectedDatasetId);
            toast.success('PDF report downloaded');
        } catch (error) {
            toast.error('Failed to download report');
        } finally {
            setDownloadingPdf(false);
        }
    };

    const handleExportCsv = () => {
        if (!summary?.equipment_data?.length) {
            toast.error('No data to export');
            return;
        }
        const name = summary?.filename?.replace(/\.[^/.]+$/, '') || 'equipment_summary';
        datasetAPI.exportSummaryAsCsv(summary, name);
        toast.success('CSV exported');
    };

    const handleLogout = () => {
        logout();
        toast.success('Logged out successfully');
    };

    return (
        <div className="min-h-screen p-4 md:p-6 lg:p-8">
            {/* Header */}
            <motion.header
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass-card p-4 md:p-6 mb-6"
            >
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div className="flex items-center gap-4">
                        <motion.div
                            className="p-3 rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 shadow-lg shadow-primary-500/20"
                            whileHover={{ scale: 1.05, rotate: 3 }}
                        >
                            <FiActivity className="w-6 h-6 text-white" />
                        </motion.div>
                        <div>
                            <h1 className="text-xl md:text-2xl font-bold text-slate-900 dark:text-white">
                                Chemical Equipment Visualizer
                            </h1>
                            <p className="text-slate-600 dark:text-white/50 text-sm">
                                Welcome back, <span className="text-primary-600 dark:text-primary-400 font-medium">{user?.username?.startsWith('guest_') ? 'Guest' : user?.username}</span>
                            </p>
                        </div>
                    </div>

                    <div className="flex items-center gap-2">
                        <ThemeToggle />
                        <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={handleRefresh}
                            disabled={refreshing}
                            className="btn-secondary !px-4 !py-2 flex items-center gap-2"
                        >
                            <FiRefreshCw className={`w-4 h-4 ${refreshing ? 'animate-spin' : ''}`} />
                            <span className="hidden sm:inline">Refresh</span>
                        </motion.button>

                        <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={() => setUploadModalOpen(true)}
                            className="btn-primary !px-4 !py-2 flex items-center gap-2"
                        >
                            <FiUploadCloud className="w-4 h-4" />
                            <span className="hidden sm:inline">Upload CSV</span>
                        </motion.button>

                        <motion.button
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                            onClick={handleExportCsv}
                            disabled={!summary?.equipment_data?.length}
                            className="btn-secondary !px-4 !py-2 flex items-center gap-2"
                            title="Export as CSV"
                        >
                            <FiFileText className="w-4 h-4" />
                            <span className="hidden sm:inline">CSV</span>
                        </motion.button>
                        <motion.button
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                            onClick={handleDownloadPdf}
                            disabled={!summary || downloadingPdf}
                            className="btn-secondary !px-4 !py-2 flex items-center gap-2"
                        >
                            {downloadingPdf ? (
                                <div className="animate-spin rounded-full h-4 w-4 border-2 border-transparent border-t-current" />
                            ) : (
                                <FiDownload className="w-4 h-4" />
                            )}
                            <span className="hidden sm:inline">PDF</span>
                        </motion.button>

                        <motion.button
                            whileHover={{ scale: 1.05 }}
                            whileTap={{ scale: 0.95 }}
                            onClick={handleLogout}
                            className="p-2 rounded-xl bg-red-500/10 text-red-400 hover:bg-red-500/20 transition-colors"
                            title="Logout"
                        >
                            <FiLogOut className="w-5 h-5" />
                        </motion.button>
                    </div>
                </div>
            </motion.header>

            {/* Main Content */}
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
                {/* Main Dashboard - 3 columns */}
                <div className="lg:col-span-3 space-y-6">
                    {/* KPI Cards */}
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                        {loading ? (
                            [0, 0.1, 0.2, 0.3].map((delay, i) => (
                                <SkeletonCard key={i} delay={delay} />
                            ))
                        ) : (
                            <>
                                <KPICard title="Total Equipment" value={summary?.total_equipment ?? 0} icon={FiBox} color="teal" delay={0} />
                                <KPICard title="Avg Flowrate" value={summary?.avg_flowrate?.toFixed(1) ?? '0'} unit="m³/h" icon={FiDroplet} color="cyan" delay={0.1} />
                                <KPICard title="Avg Pressure" value={summary?.avg_pressure?.toFixed(1) ?? '0'} unit="bar" icon={FiTrendingUp} color="green" delay={0.2} />
                                <KPICard title="Avg Temperature" value={summary?.avg_temperature?.toFixed(1) ?? '0'} unit="°C" icon={FiThermometer} color="amber" delay={0.3} />
                            </>
                        )}
                    </div>

                    {/* Charts */}
                    {loading ? (
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                            <ChartSkeleton delay={0} />
                            <ChartSkeleton delay={0.1} />
                            <div className="lg:col-span-2">
                                <ChartSkeleton delay={0.2} />
                            </div>
                        </div>
                    ) : summary ? (
                        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                            <EquipmentDistributionChart data={summary.equipment_distribution} />
                            <EquipmentTypeDoughnut data={summary.equipment_distribution} />
                            <div className="lg:col-span-2">
                                <ParametersLineChart data={summary.equipment_data} />
                            </div>
                        </div>
                    ) : (
                        <EmptyState onUpload={() => setUploadModalOpen(true)} />
                    )}
                </div>

                {/* Sidebar - History Panel */}
                <div className="lg:col-span-1">
                    <HistoryPanel
                        datasets={history}
                        selectedId={selectedDatasetId}
                        onSelect={handleDatasetSelect}
                        loading={historyLoading}
                    />
                </div>
            </div>

            {/* Upload Modal */}
            <UploadModal
                isOpen={uploadModalOpen}
                onClose={() => setUploadModalOpen(false)}
                onUploadSuccess={handleUploadSuccess}
            />
        </div>
    );
};

export default Dashboard;
