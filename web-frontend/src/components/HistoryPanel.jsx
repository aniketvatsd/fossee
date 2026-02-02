/**
 * Dataset History Panel Component
 */
import { motion } from 'framer-motion';
import { FiClock, FiDatabase, FiChevronRight } from 'react-icons/fi';

const HistoryPanel = ({ datasets, selectedId, onSelect, loading }) => {
    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    if (loading) {
        return (
            <div className="glass-card p-6">
                <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
                    <FiClock className="w-5 h-5 text-primary-500 dark:text-primary-400" />
                    Recent Datasets
                </h3>
                <div className="space-y-3">
                    {[1, 2, 3].map((i) => (
                        <div key={i} className="animate-pulse">
                            <div className="h-16 bg-white/5 rounded-xl" />
                        </div>
                    ))}
                </div>
            </div>
        );
    }

    if (!datasets || datasets.length === 0) {
        return (
            <div className="glass-card p-6">
                <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                    <FiClock className="w-5 h-5 text-primary-400" />
                    Recent Datasets
                </h3>
                <div className="text-center py-8">
                    <FiDatabase className="w-12 h-12 text-slate-300 dark:text-white/20 mx-auto mb-3" />
                    <p className="text-slate-500 dark:text-white/40 text-sm">No datasets uploaded yet</p>
                </div>
            </div>
        );
    }

    return (
        <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="glass-card p-6"
        >
            <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-4 flex items-center gap-2">
                <FiClock className="w-5 h-5 text-primary-500 dark:text-primary-400" />
                Recent Datasets
                <span className="ml-auto text-sm font-normal text-slate-500 dark:text-white/40">
                    {datasets.length} of 5
                </span>
            </h3>

            <div className="space-y-2">
                {datasets.map((dataset, index) => (
                    <motion.button
                        key={dataset.id}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.1 }}
                        onClick={() => onSelect(dataset.id)}
                        className={`w-full p-4 rounded-xl text-left transition-all duration-300 group ${selectedId === dataset.id
                                ? 'bg-primary-100 dark:bg-primary-500/20 border border-primary-300 dark:border-primary-500/30'
                                : 'bg-slate-100 dark:bg-white/5 hover:bg-slate-200 dark:hover:bg-white/10 border border-transparent'
                            }`}
                    >
                        <div className="flex items-center justify-between">
                            <div className="flex-1 min-w-0">
                                <p className="text-slate-900 dark:text-white font-medium truncate" title={dataset.filename}>
                                    {dataset.filename}
                                </p>
                                <div className="flex items-center gap-3 mt-1">
                                    <span className="text-slate-500 dark:text-white/40 text-xs">
                                        {formatDate(dataset.uploaded_at)}
                                    </span>
                                    <span className="text-primary-600 dark:text-primary-400 text-xs">
                                        {dataset.total_equipment} items
                                    </span>
                                </div>
                            </div>
                            <FiChevronRight
                                className={`w-5 h-5 transition-all duration-300 ${selectedId === dataset.id
                                        ? 'text-primary-500 dark:text-primary-400 translate-x-0'
                                        : 'text-slate-400 dark:text-white/20 -translate-x-2 group-hover:translate-x-0 group-hover:text-slate-600 dark:group-hover:text-white/40'
                                    }`}
                            />
                        </div>
                    </motion.button>
                ))}
            </div>
        </motion.div>
    );
};

export default HistoryPanel;
