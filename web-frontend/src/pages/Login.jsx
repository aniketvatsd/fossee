/**
 * Login Page Component
 * Guest, Google, or username/password sign-in
 */
import { useState } from 'react';
import { motion } from 'framer-motion';
import { GoogleOAuthProvider, GoogleLogin } from '@react-oauth/google';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import { FiUser, FiLock, FiLogIn, FiActivity, FiUserPlus } from 'react-icons/fi';
import ThemeToggle from '../components/ThemeToggle';

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';

const Login = () => {
    const [username, setUsername] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [guestLoading, setGuestLoading] = useState(false);
    const { login, loginAsGuest, loginWithGoogle } = useAuth();

    const handleGuestLogin = async () => {
        setGuestLoading(true);
        try {
            await loginAsGuest();
            toast.success('Welcome! You can upload and explore data.');
        } catch (error) {
            const msg = error.apiUnreachable ? error.message : (error.response?.data?.error || 'Guest login failed');
            toast.error(msg);
        } finally {
            setGuestLoading(false);
        }
    };

    const handleGoogleSuccess = async (credentialResponse) => {
        if (!credentialResponse?.credential) return;
        setLoading(true);
        try {
            await loginWithGoogle(credentialResponse.credential);
            toast.success('Signed in with Google!');
        } catch (error) {
            const msg = error.response?.data?.error || 'Google sign-in failed';
            toast.error(msg);
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!username || !password) {
            toast.error('Please enter username and password');
            return;
        }

        setLoading(true);

        try {
            await login(username, password);
            toast.success('Login successful!');
        } catch (error) {
            const message = error.apiUnreachable
                ? (error.message || 'Cannot connect to API. Is the backend running?')
                : (error.response?.data?.error || 'Login failed. Please try again.');
            toast.error(message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
            {/* Theme toggle - top right */}
            <div className="absolute top-6 right-6 z-10">
                <ThemeToggle />
            </div>

            {/* Animated background elements */}
            <div className="absolute inset-0 overflow-hidden pointer-events-none">
                <motion.div
                    className="absolute -top-40 -right-40 w-80 h-80 bg-primary-500/20 rounded-full blur-3xl"
                    animate={{
                        scale: [1, 1.2, 1],
                        opacity: [0.3, 0.5, 0.3],
                    }}
                    transition={{
                        duration: 8,
                        repeat: Infinity,
                        ease: 'easeInOut',
                    }}
                />
                <motion.div
                    className="absolute -bottom-40 -left-40 w-80 h-80 bg-accent-500/20 rounded-full blur-3xl"
                    animate={{
                        scale: [1.2, 1, 1.2],
                        opacity: [0.5, 0.3, 0.5],
                    }}
                    transition={{
                        duration: 8,
                        repeat: Infinity,
                        ease: 'easeInOut',
                    }}
                />
                <motion.div
                    className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-96 h-96 bg-primary-500/10 rounded-full blur-3xl"
                    animate={{
                        rotate: 360,
                    }}
                    transition={{
                        duration: 20,
                        repeat: Infinity,
                        ease: 'linear',
                    }}
                />
            </div>

            {/* Login Card */}
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, ease: 'easeOut' }}
                className="w-full max-w-md"
            >
                <div className="glass-card p-8 md:p-10">
                    {/* Logo and Title */}
                    <motion.div
                        initial={{ opacity: 0, y: -20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.2, duration: 0.5 }}
                        className="text-center mb-8"
                    >
                        <motion.div
                            className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-primary-500 to-primary-600 shadow-lg shadow-primary-500/25 mb-4"
                            whileHover={{ scale: 1.05, rotate: 3 }}
                            whileTap={{ scale: 0.95 }}
                        >
                            <FiActivity className="w-8 h-8 text-white" />
                        </motion.div>
                        <h1 className="text-2xl md:text-3xl font-bold text-slate-900 dark:text-white mb-2">
                            Chemical Equipment
                        </h1>
                        <p className="text-lg gradient-text font-semibold">
                            Parameter Visualizer
                        </p>
                        <p className="text-slate-600 dark:text-white/50 text-sm mt-2">
                            Sign in or continue as guest to explore
                        </p>
                    </motion.div>

                    {/* Continue as Guest - primary CTA */}
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.25 }}
                    >
                        <button
                            type="button"
                            onClick={handleGuestLogin}
                            disabled={loading || guestLoading}
                            className="w-full py-4 rounded-xl font-semibold flex items-center justify-center gap-2
                                       bg-gradient-to-r from-primary-500 to-primary-600 text-white
                                       hover:from-primary-600 hover:to-primary-700
                                       disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                        >
                            {guestLoading ? (
                                <div className="animate-spin rounded-full h-5 w-5 border-2 border-transparent border-t-current" />
                            ) : (
                                <FiUserPlus className="w-5 h-5" />
                            )}
                            {guestLoading ? 'Continuing...' : 'Continue as Guest'}
                        </button>
                    </motion.div>

                    <div className="relative my-6">
                        <div className="absolute inset-0 flex items-center">
                            <div className="w-full border-t border-slate-300 dark:border-white/20" />
                        </div>
                        <div className="relative flex justify-center text-sm">
                            <span className="px-3 bg-transparent text-slate-500 dark:text-white/40">or sign in</span>
                        </div>
                    </div>

                    {/* Google Sign-In - only when configured */}
                    {GOOGLE_CLIENT_ID && (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="mb-5"
                        >
                            <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
                                <div className="flex justify-center">
                                    <GoogleLogin
                                        onSuccess={handleGoogleSuccess}
                                        onError={() => toast.error('Google sign-in failed')}
                                        theme="filled_black"
                                        size="large"
                                        text="continue_with"
                                        shape="rectangular"
                                        width="320"
                                    />
                                </div>
                            </GoogleOAuthProvider>
                        </motion.div>
                    )}

                    {/* Username / Password Form */}
                    <form onSubmit={handleSubmit} className="space-y-5">
                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.3, duration: 0.5 }}
                        >
                            <label className="block text-slate-600 dark:text-white/70 text-sm font-medium mb-2">
                                Username
                            </label>
                            <div className="relative">
                                <FiUser className="absolute left-4 top-1/2 transform -translate-y-1/2 text-slate-400 dark:text-white/40" />
                                <input
                                    type="text"
                                    value={username}
                                    onChange={(e) => setUsername(e.target.value)}
                                    className="input-field pl-12"
                                    placeholder="Enter your username"
                                    disabled={loading}
                                />
                            </div>
                        </motion.div>

                        <motion.div
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.4, duration: 0.5 }}
                        >
                            <label className="block text-slate-600 dark:text-white/70 text-sm font-medium mb-2">
                                Password
                            </label>
                            <div className="relative">
                                <FiLock className="absolute left-4 top-1/2 transform -translate-y-1/2 text-slate-400 dark:text-white/40" />
                                <input
                                    type="password"
                                    value={password}
                                    onChange={(e) => setPassword(e.target.value)}
                                    className="input-field pl-12"
                                    placeholder="Enter your password"
                                    disabled={loading}
                                />
                            </div>
                        </motion.div>

                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            animate={{ opacity: 1, y: 0 }}
                            transition={{ delay: 0.5, duration: 0.5 }}
                        >
                            <button
                                type="submit"
                                disabled={loading}
                                className="w-full btn-primary flex items-center justify-center gap-2 py-4"
                            >
                                {loading ? (
                                    <>
                                        <div className="animate-spin rounded-full h-5 w-5 border-2 border-transparent border-t-current" />
                                        <span>Signing in...</span>
                                    </>
                                ) : (
                                    <>
                                        <FiLogIn className="w-5 h-5" />
                                        <span>Sign In</span>
                                    </>
                                )}
                            </button>
                        </motion.div>
                    </form>

                    {/* Hint for existing users */}
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: 0.7, duration: 0.5 }}
                        className="mt-6 p-4 bg-slate-100 dark:bg-white/5 rounded-xl border border-slate-200 dark:border-white/10"
                    >
                        <p className="text-slate-600 dark:text-white/60 text-sm text-center">
                            Have an account? Use the form above. Or run <code className="text-xs bg-slate-200 dark:bg-white/10 px-1 rounded">createsuperuser</code> for admin access.
                        </p>
                    </motion.div>
                </div>
            </motion.div>
        </div>
    );
};

export default Login;
