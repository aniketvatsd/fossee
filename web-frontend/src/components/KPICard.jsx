/**
 * Animated KPI Card Component
 */
import { motion } from 'framer-motion';

const KPICard = ({ title, value, unit, icon: Icon, color, delay = 0 }) => {
    const colorClasses = {
        blue: 'from-blue-500 to-blue-600',
        teal: 'from-teal-500 to-teal-600',
        green: 'from-green-500 to-green-600',
        purple: 'from-purple-500 to-purple-600',
        orange: 'from-orange-500 to-orange-600',
        amber: 'from-amber-500 to-amber-600',
        pink: 'from-pink-500 to-pink-600',
        cyan: 'from-cyan-500 to-cyan-600',
    };

    const glowClasses = {
        blue: 'shadow-blue-500/20',
        teal: 'shadow-teal-500/25',
        green: 'shadow-green-500/20',
        purple: 'shadow-purple-500/20',
        orange: 'shadow-orange-500/20',
        amber: 'shadow-amber-500/25',
        pink: 'shadow-pink-500/20',
        cyan: 'shadow-cyan-500/20',
    };

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay, duration: 0.5, ease: 'easeOut' }}
            whileHover={{ scale: 1.02, y: -5 }}
            className={`kpi-card relative overflow-hidden group`}
        >
            {/* Background gradient glow */}
            <div className={`absolute inset-0 bg-gradient-to-br ${colorClasses[color] || colorClasses.teal} opacity-0 group-hover:opacity-10 transition-opacity duration-500`} />

            {/* Icon container */}
            <div className="flex items-start justify-between mb-4">
                <motion.div
                    className={`p-3 rounded-xl bg-gradient-to-br ${colorClasses[color] || colorClasses.teal} shadow-lg ${glowClasses[color] || glowClasses.teal}`}
                    whileHover={{ rotate: 10 }}
                    transition={{ type: 'spring', stiffness: 300 }}
                >
                    <Icon className="w-6 h-6 text-white" />
                </motion.div>

                {/* Decorative dots */}
                <div className="flex gap-1 opacity-30">
                    <div className="w-1.5 h-1.5 rounded-full bg-slate-400 dark:bg-white/50" />
                    <div className="w-1.5 h-1.5 rounded-full bg-slate-300 dark:bg-white/30" />
                    <div className="w-1.5 h-1.5 rounded-full bg-slate-200 dark:bg-white/20" />
                </div>
            </div>

            {/* Value */}
            <motion.div
                initial={{ opacity: 0, scale: 0.5 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: delay + 0.2, duration: 0.4 }}
                className="mb-1"
            >
                <span className="text-3xl md:text-4xl font-bold text-slate-900 dark:text-white">
                    {typeof value === 'number' ? value.toLocaleString() : value}
                </span>
                {unit && (
                    <span className="text-lg text-slate-500 dark:text-white/50 ml-1">{unit}</span>
                )}
            </motion.div>

            {/* Title */}
            <p className="text-slate-600 dark:text-white/60 text-sm font-medium">{title}</p>

            {/* Bottom accent line */}
            <motion.div
                className={`absolute bottom-0 left-0 h-1 bg-gradient-to-r ${colorClasses[color] || colorClasses.teal}`}
                initial={{ width: 0 }}
                animate={{ width: '100%' }}
                transition={{ delay: delay + 0.3, duration: 0.6 }}
            />
        </motion.div>
    );
};

export default KPICard;
