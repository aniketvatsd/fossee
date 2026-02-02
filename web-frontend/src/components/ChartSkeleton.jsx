/**
 * Skeleton placeholder for chart containers
 */
import { motion } from 'framer-motion';

const ChartSkeleton = ({ delay = 0 }) => (
    <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay, duration: 0.3 }}
        className="glass-card p-6 h-[320px]"
    >
        <div className="h-5 w-1/3 rounded bg-slate-200 dark:bg-white/10 animate-pulse mb-6" />
        <div className="h-full rounded-xl bg-slate-200 dark:bg-white/10 animate-pulse" />
    </motion.div>
);

export default ChartSkeleton;
