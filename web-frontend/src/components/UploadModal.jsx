/**
 * CSV Upload Modal Component
 * Rendered via Portal so it stays on-screen and isn't clipped by parent layout.
 */
import { useState, useCallback } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { FiUploadCloud, FiX, FiFile, FiCheck, FiAlertCircle } from 'react-icons/fi';
import { datasetAPI, getApiErrorMessage } from '../services/api';
import toast from 'react-hot-toast';

const UploadModal = ({ isOpen, onClose, onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [dragActive, setDragActive] = useState(false);

    const handleDrag = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === 'dragenter' || e.type === 'dragover') {
            setDragActive(true);
        } else if (e.type === 'dragleave') {
            setDragActive(false);
        }
    }, []);

    const handleDrop = useCallback((e) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);

        const droppedFile = e.dataTransfer.files[0];
        if (droppedFile && droppedFile.name.toLowerCase().endsWith('.csv')) {
            setFile(droppedFile);
        } else {
            toast.error('Please upload a CSV file');
        }
    }, []);

    const handleFileSelect = (e) => {
        const selectedFile = e.target.files[0];
        if (selectedFile) {
            setFile(selectedFile);
        }
    };

    const handleUpload = async () => {
        if (!file) {
            toast.error('Please select a file');
            return;
        }

        setUploading(true);
        setProgress(0);

        try {
            const result = await datasetAPI.upload(file, (percent) => {
                setProgress(percent);
            });

            toast.success('Dataset uploaded successfully!');
            onUploadSuccess(result.dataset);
            handleClose();
        } catch (error) {
            const message = getApiErrorMessage(error, 'Upload failed. Please try again.');
            toast.error(message);
        } finally {
            setUploading(false);
            setProgress(0);
        }
    };

    const handleClose = () => {
        if (!uploading) {
            setFile(null);
            setProgress(0);
            onClose();
        }
    };

    const formatFileSize = (bytes) => {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    };

    const modalContent = (
        <AnimatePresence>
            {isOpen && (
                <>
                    {/* Backdrop */}
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        onClick={handleClose}
                        className="fixed inset-0 bg-black/60 backdrop-blur-sm z-[100]"
                    />

                    {/* Modal: fixed flex center + max height so it never goes off-screen */}
                    <motion.div
                        initial={{ opacity: 0, scale: 0.95 }}
                        animate={{ opacity: 1, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.95 }}
                        transition={{ type: 'spring', damping: 25, stiffness: 300 }}
                        className="fixed inset-0 z-[100] flex items-center justify-center p-4 pointer-events-none"
                    >
                        <div
                            className="glass-card p-6 w-full max-w-lg max-h-[90vh] overflow-y-auto pointer-events-auto"
                            onClick={(e) => e.stopPropagation()}
                        >
                            {/* Header */}
                            <div className="flex items-center justify-between mb-6">
                                <h2 className="text-xl font-bold text-slate-900 dark:text-white">Upload Dataset</h2>
                                <button
                                    onClick={handleClose}
                                    disabled={uploading}
                                    className="p-2 rounded-lg hover:bg-slate-200 dark:hover:bg-white/10 transition-colors disabled:opacity-50"
                                >
                                    <FiX className="w-5 h-5 text-slate-600 dark:text-white/70" />
                                </button>
                            </div>

                            {/* Drop Zone */}
                            <div
                                onDragEnter={handleDrag}
                                onDragLeave={handleDrag}
                                onDragOver={handleDrag}
                                onDrop={handleDrop}
                                className={`relative border-2 border-dashed rounded-2xl p-8 text-center transition-all duration-300 ${dragActive
                                        ? 'border-primary-500 bg-primary-500/10'
                                        : 'border-white/20 hover:border-white/40'
                                    }`}
                            >
                                <input
                                    type="file"
                                    accept=".csv"
                                    onChange={handleFileSelect}
                                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                                    disabled={uploading}
                                />

                                {file ? (
                                    <motion.div
                                        initial={{ opacity: 0, scale: 0.9 }}
                                        animate={{ opacity: 1, scale: 1 }}
                                        className="flex flex-col items-center"
                                    >
                                        <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-green-500 to-green-600 flex items-center justify-center mb-4">
                                            <FiFile className="w-8 h-8 text-white" />
                                        </div>
                                        <p className="text-slate-900 dark:text-white font-medium mb-1">{file.name}</p>
                                        <p className="text-slate-500 dark:text-white/50 text-sm">{formatFileSize(file.size)}</p>
                                    </motion.div>
                                ) : (
                                    <div className="flex flex-col items-center">
                                        <motion.div
                                            animate={{ y: dragActive ? -5 : 0 }}
                                            className="w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center mb-4"
                                        >
                                            <FiUploadCloud className="w-8 h-8 text-white" />
                                        </motion.div>
                                        <p className="text-slate-900 dark:text-white font-medium mb-1">
                                            Drop your CSV file here
                                        </p>
                                        <p className="text-slate-500 dark:text-white/50 text-sm">
                                            or click to browse
                                        </p>
                                    </div>
                                )}
                            </div>

                            {/* Required columns info */}
                            <div className="mt-4 p-4 bg-slate-100 dark:bg-white/5 rounded-xl">
                                <p className="text-slate-600 dark:text-white/60 text-sm mb-2 flex items-center gap-2">
                                    <FiAlertCircle className="w-4 h-4" />
                                    Required columns:
                                </p>
                                <div className="flex flex-wrap gap-2">
                                    {['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature'].map((col) => (
                                        <span
                                            key={col}
                                            className="px-2 py-1 bg-primary-100 dark:bg-primary-500/20 text-primary-700 dark:text-primary-300 text-xs rounded-lg"
                                        >
                                            {col}
                                        </span>
                                    ))}
                                </div>
                            </div>

                            {/* Progress Bar */}
                            {uploading && (
                                <motion.div
                                    initial={{ opacity: 0, height: 0 }}
                                    animate={{ opacity: 1, height: 'auto' }}
                                    className="mt-4"
                                >
                                    <div className="flex items-center justify-between text-sm mb-2">
                                        <span className="text-slate-600 dark:text-white/60">Uploading...</span>
                                        <span className="text-primary-600 dark:text-primary-400 font-medium">{progress}%</span>
                                    </div>
                                    <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                                        <motion.div
                                            initial={{ width: 0 }}
                                            animate={{ width: `${progress}%` }}
                                            className="h-full bg-gradient-to-r from-primary-500 to-accent-500 rounded-full"
                                        />
                                    </div>
                                </motion.div>
                            )}

                            {/* Actions */}
                            <div className="flex gap-3 mt-6">
                                <button
                                    onClick={handleClose}
                                    disabled={uploading}
                                    className="flex-1 btn-secondary"
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleUpload}
                                    disabled={!file || uploading}
                                    className="flex-1 btn-primary flex items-center justify-center gap-2"
                                >
                                    {uploading ? (
                                        <>
                                            <div className="animate-spin rounded-full h-4 w-4 border-t-2 border-b-2 border-white" />
                                            <span>Uploading...</span>
                                        </>
                                    ) : (
                                        <>
                                            <FiCheck className="w-4 h-4" />
                                            <span>Upload</span>
                                        </>
                                    )}
                                </button>
                            </div>
                        </div>
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );

    return typeof document !== 'undefined'
        ? createPortal(modalContent, document.body)
        : modalContent;
};

export default UploadModal;
