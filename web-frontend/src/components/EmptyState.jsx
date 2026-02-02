/**
 * Premium empty state — illustration-style with CTA
 */
import { motion } from 'framer-motion';
import { FiUploadCloud } from 'react-icons/fi';

const EmptyState = ({ onUpload }) => (
    <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="glass-card p-12 md:p-16 text-center"
    >
        {/* Decorative ring */}
        <motion.div
            className="relative inline-flex items-center justify-center w-28 h-28 rounded-full mb-8"
            animate={{
                boxShadow: [
                    '0 0 0 0 rgba(20, 184, 166, 0.2)',
                    '0 0 0 20px rgba(20, 184, 166, 0)',
                ],
            }}
            transition={{ duration: 2, repeat: Infinity, ease: 'easeOut' }}
        >
            <div className="absolute inset-0 rounded-full bg-gradient-to-br from-primary-500/20 to-primary-600/10 border border-primary-500/20" />
            <FiUploadCloud className="relative w-12 h-12 text-primary-400" />
        </motion.div>

        <h3 className="text-xl md:text-2xl font-bold text-slate-900 dark:text-white mb-2">
            No data yet
        </h3>
        <p className="text-slate-600 dark:text-white/60 max-w-sm mx-auto mb-8">
            Upload a CSV with equipment data to see KPIs, distribution charts, and parameter trends.
        </p>

        <motion.button
            onClick={onUpload}
            className="btn-primary inline-flex items-center gap-2"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
        >
            <FiUploadCloud className="w-5 h-5" />
            Upload your first dataset
        </motion.button>

        <p className="mt-6 text-xs text-slate-500 dark:text-white/40">
            Required columns: Equipment Name, Type, Flowrate, Pressure, Temperature
        </p>
    </motion.div>
);

export default EmptyState;
