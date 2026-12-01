import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import styles from './DiagnosisHistoryCard.module.css';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip);

const MONTH_ABBREVIATIONS = {
  January: 'Jan',
  February: 'Feb',
  March: 'Mar',
  April: 'Apr',
  May: 'May',
  June: 'Jun',
  July: 'Jul',
  August: 'Aug',
  September: 'Sep',
  October: 'Oct',
  November: 'Nov',
  December: 'Dec',
};

export default function BloodPressureChart({ diagnosisHistory = [] }) {
  // The panel label reads "Last 6 months" — rather than leave that
  // purely decorative, the chart actually shows the most recent 6
  // entries the API returned (still real data, just windowed to
  // match what the design communicates).
  const recentHistory = diagnosisHistory.slice(-6);

  const labels = recentHistory.map(
    (entry) => `${MONTH_ABBREVIATIONS[entry.month] ?? entry.month} ${entry.year}`
  );

  const data = {
    labels,
    datasets: [
      {
        label: 'Systolic',
        data: recentHistory.map((entry) => entry.blood_pressure.systolic.value),
        borderColor: '#e66fd2',
        backgroundColor: '#e66fd2',
        pointBackgroundColor: '#e66fd2',
        pointRadius: 5,
        pointHoverRadius: 6,
        borderWidth: 2,
        tension: 0.4,
      },
      {
        label: 'Diastolic',
        data: recentHistory.map((entry) => entry.blood_pressure.diastolic.value),
        borderColor: '#8c6fe6',
        backgroundColor: '#8c6fe6',
        pointBackgroundColor: '#8c6fe6',
        pointRadius: 5,
        pointHoverRadius: 6,
        borderWidth: 2,
        tension: 0.4,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false }, // custom legend rendered in DiagnosisHistoryCard
      tooltip: {
        callbacks: {
          label: (context) => `${context.dataset.label}: ${context.parsed.y}`,
        },
      },
    },
    scales: {
      y: {
        min: 60,
        max: 180,
        ticks: { stepSize: 20, color: '#707070' },
        grid: { color: '#e8e5f2' },
      },
      x: {
        ticks: { color: '#707070' },
        grid: { display: false },
      },
    },
  };

  return (
    <div className={styles.chartCanvas} role="img" aria-label="Blood pressure chart, see table below for exact values">
      <Line data={data} options={options} />

      {/* Accessible text alternative for screen reader users, since the
          canvas-rendered chart has no inherent text content. */}
      <table className="visually-hidden">
        <caption>Blood pressure readings for the last {recentHistory.length} months</caption>
        <thead>
          <tr>
            <th scope="col">Month</th>
            <th scope="col">Systolic</th>
            <th scope="col">Diastolic</th>
          </tr>
        </thead>
        <tbody>
          {recentHistory.map((entry) => (
            <tr key={`${entry.month}-${entry.year}`}>
              <th scope="row">
                {entry.month} {entry.year}
              </th>
              <td>{entry.blood_pressure.systolic.value}</td>
              <td>{entry.blood_pressure.diastolic.value}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
