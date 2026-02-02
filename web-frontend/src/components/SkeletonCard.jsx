/**
 * Skeleton placeholder for KPI cards — shimmer effect
 */
import { motion } from 'framer-motion';

const SkeletonCard = ({ delay = 0 }) => (
    <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay, duration: 0.3 }}
        className="glass-card p-6"
    >
        <div className="flex items-start justify-between mb-4">
            <div className="w-12 h-12 rounded-xl bg-slate-200 dark:bg-white/10 animate-pulse" />
            <div className="flex gap-1.5 opacity-40">
                <div className="w-1.5 h-1.5 rounded-full bg-slate-400 dark:bg-white/30" />
                <div className="w-1.5 h-1.5 rounded-full bg-slate-300 dark:bg-white/20" />
                <div className="w-1.5 h-1.5 rounded-full bg-slate-200 dark:bg-white/10" />
            </div>
        </div>
        <div className="h-9 w-24 rounded-lg bg-slate-200 dark:bg-white/10 animate-pulse mb-2" />
        <div className="h-4 w-20 rounded bg-slate-200 dark:bg-white/10 animate-pulse" />
        <div className="mt-4 h-1 w-full rounded-full bg-slate-200 dark:bg-white/10 animate-pulse" />
    </motion.div>
);

export default SkeletonCard;
