/**
 * Theme toggle button — sun / moon with smooth transition
 */
import { motion } from 'framer-motion';
import { FiSun, FiMoon } from 'react-icons/fi';
import { useTheme } from '../context/ThemeContext';

const ThemeToggle = () => {
    const { theme, toggleTheme } = useTheme();

    return (
        <motion.button
            type="button"
            onClick={toggleTheme}
            className="p-2.5 rounded-xl bg-white/10 hover:bg-white/15 border border-white/10 hover:border-white/20 transition-colors"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            aria-label={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
        >
            {theme === 'dark' ? (
                <FiSun className="w-5 h-5 text-amber-400/90" />
            ) : (
                <FiMoon className="w-5 h-5 text-slate-600" />
            )}
        </motion.button>
    );
};

export default ThemeToggle;
