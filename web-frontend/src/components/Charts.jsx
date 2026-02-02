/**
 * Chart Components using Chart.js
 */
import { useEffect, useRef } from 'react';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    BarElement,
    LineElement,
    PointElement,
    ArcElement,
    Title,
    Tooltip,
    Legend,
    Filler,
} from 'chart.js';
import { Bar, Line, Doughnut } from 'react-chartjs-2';
import { motion } from 'framer-motion';

// Register Chart.js components
ChartJS.register(
    CategoryScale,
    LinearScale,
    BarElement,
    LineElement,
    PointElement,
    ArcElement,
    Title,
    Tooltip,
    Legend,
    Filler
);

// Common chart options
const commonOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            display: true,
            position: 'top',
            labels: {
                color: 'rgba(255, 255, 255, 0.7)',
                padding: 20,
                font: {
                    family: 'Plus Jakarta Sans',
                    size: 12,
                },
            },
        },
        tooltip: {
            backgroundColor: 'rgba(30, 41, 59, 0.95)',
            titleColor: '#fff',
            bodyColor: 'rgba(255, 255, 255, 0.8)',
            borderColor: 'rgba(255, 255, 255, 0.1)',
            borderWidth: 1,
            padding: 12,
            cornerRadius: 8,
            titleFont: {
                family: 'Plus Jakarta Sans',
                size: 14,
                weight: 600,
            },
            bodyFont: {
                family: 'Plus Jakarta Sans',
                size: 13,
            },
        },
    },
    scales: {
        x: {
            grid: {
                color: 'rgba(255, 255, 255, 0.05)',
                drawBorder: false,
            },
            ticks: {
                color: 'rgba(255, 255, 255, 0.5)',
                font: {
                    family: 'Plus Jakarta Sans',
                    size: 11,
                },
            },
        },
        y: {
            grid: {
                color: 'rgba(255, 255, 255, 0.05)',
                drawBorder: false,
            },
            ticks: {
                color: 'rgba(255, 255, 255, 0.5)',
                font: {
                    family: 'Plus Jakarta Sans',
                    size: 11,
                },
            },
        },
    },
};

/**
 * Equipment Distribution Bar Chart
 */
export const EquipmentDistributionChart = ({ data }) => {
    if (!data || Object.keys(data).length === 0) {
        return <EmptyChart message="No distribution data available" />;
    }

    const labels = Object.keys(data);
    const values = Object.values(data);

    // Generate gradient colors
    const colors = labels.map((_, i) => {
        const hue = (i * 360) / labels.length;
        return `hsla(${hue}, 70%, 60%, 0.8)`;
    });

    const chartData = {
        labels,
        datasets: [
            {
                label: 'Equipment Count',
                data: values,
                backgroundColor: colors,
                borderColor: colors.map(c => c.replace('0.8', '1')),
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false,
            },
        ],
    };

    const options = {
        ...commonOptions,
        plugins: {
            ...commonOptions.plugins,
            legend: {
                display: false,
            },
        },
    };

    return (
        <ChartWrapper title="Equipment Type Distribution">
            <Bar data={chartData} options={options} />
        </ChartWrapper>
    );
};

/**
 * Parameters Line Chart (Flowrate, Pressure, Temperature)
 */
export const ParametersLineChart = ({ data }) => {
    if (!data || data.length === 0) {
        return <EmptyChart message="No parameter data available" />;
    }

    // Limit to first 20 items for readability
    const limitedData = data.slice(0, 20);
    const labels = limitedData.map((item, i) => item.name?.substring(0, 10) || `Eq-${i + 1}`);

    const chartData = {
        labels,
        datasets: [
            {
                label: 'Flowrate (m³/h)',
                data: limitedData.map(item => item.flowrate || 0),
                borderColor: 'rgba(99, 102, 241, 1)',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6,
            },
            {
                label: 'Pressure (bar)',
                data: limitedData.map(item => item.pressure || 0),
                borderColor: 'rgba(34, 197, 94, 1)',
                backgroundColor: 'rgba(34, 197, 94, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6,
            },
            {
                label: 'Temperature (°C)',
                data: limitedData.map(item => item.temperature || 0),
                borderColor: 'rgba(249, 115, 22, 1)',
                backgroundColor: 'rgba(249, 115, 22, 0.1)',
                fill: true,
                tension: 0.4,
                pointRadius: 4,
                pointHoverRadius: 6,
            },
        ],
    };

    return (
        <ChartWrapper title="Equipment Parameters">
            <Line data={chartData} options={commonOptions} />
        </ChartWrapper>
    );
};

/**
 * Equipment Type Doughnut Chart
 */
export const EquipmentTypeDoughnut = ({ data }) => {
    if (!data || Object.keys(data).length === 0) {
        return <EmptyChart message="No type data available" />;
    }

    const labels = Object.keys(data);
    const values = Object.values(data);

    // Generate colors
    const colors = labels.map((_, i) => {
        const hue = (i * 360) / labels.length;
        return `hsla(${hue}, 70%, 60%, 0.8)`;
    });

    const chartData = {
        labels,
        datasets: [
            {
                data: values,
                backgroundColor: colors,
                borderColor: 'rgba(15, 23, 42, 0.8)',
                borderWidth: 3,
                hoverOffset: 10,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        cutout: '60%',
        plugins: {
            legend: {
                position: 'right',
                labels: {
                    color: 'rgba(255, 255, 255, 0.7)',
                    padding: 15,
                    font: {
                        family: 'Plus Jakarta Sans',
                        size: 11,
                    },
                    usePointStyle: true,
                    pointStyle: 'circle',
                },
            },
            tooltip: commonOptions.plugins.tooltip,
        },
    };

    return (
        <ChartWrapper title="Equipment Type Breakdown">
            <Doughnut data={chartData} options={options} />
        </ChartWrapper>
    );
};

/**
 * Chart Wrapper Component
 */
const ChartWrapper = ({ title, children }) => (
    <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="chart-container h-[300px]"
    >
        <h3 className="text-lg font-semibold text-white mb-4">{title}</h3>
        <div className="h-[calc(100%-2rem)]">
            {children}
        </div>
    </motion.div>
);

/**
 * Empty Chart Placeholder
 */
const EmptyChart = ({ message }) => (
    <div className="chart-container h-[300px] flex items-center justify-center">
        <p className="text-white/40 text-sm">{message}</p>
    </div>
);

export default {
    EquipmentDistributionChart,
    ParametersLineChart,
    EquipmentTypeDoughnut,
};
