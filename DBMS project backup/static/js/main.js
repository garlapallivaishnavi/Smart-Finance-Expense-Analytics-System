const html = document.documentElement;
const themeToggle = document.getElementById('themeToggle');
const chartInstances = [];

function getThemeColor(name) {
    return getComputedStyle(html).getPropertyValue(name).trim();
}

function getStoredTheme() {
    return 'dark';
}

function updateThemeIcon(theme) {
    if (!themeToggle) {
        return;
    }
    const label = 'Dark theme active';
    themeToggle.innerHTML = '<i class="fa-solid fa-sun"></i>';
    themeToggle.setAttribute('aria-label', label);
    themeToggle.setAttribute('title', label);
}

function updateChartTheme() {
    const textColor = getThemeColor('--chart-text');
    const gridColor = getThemeColor('--chart-grid');

    chartInstances.forEach((chart) => {
        if (chart.options.plugins?.legend?.labels) {
            chart.options.plugins.legend.labels.color = textColor;
        }
        if (chart.options.scales) {
            Object.values(chart.options.scales).forEach((scale) => {
                if (scale.ticks) {
                    scale.ticks.color = textColor;
                }
                if (scale.grid) {
                    scale.grid.color = gridColor;
                }
            });
        }
        chart.update();
    });
}

function applyTheme(theme) {
    const nextTheme = 'dark';
    html.setAttribute('data-theme', nextTheme);
    localStorage.setItem('theme', nextTheme);
    localStorage.removeItem('finsight-theme');
    updateThemeIcon(nextTheme);
    updateChartTheme();
}

applyTheme(getStoredTheme());

if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        applyTheme('dark');
    });
}

function animateCounters() {
    document.querySelectorAll('.stat-card h3').forEach((el) => {
        const value = parseFloat(el.textContent.replace(/[^0-9.]/g, '')) || 0;
        const from = 0;
        const duration = 1200;
        let start = null;
        function step(timestamp) {
            if (!start) start = timestamp;
            const progress = Math.min((timestamp - start) / duration, 1);
            const current = Math.floor(from + progress * (value - from));
            el.textContent = el.textContent.includes('₹') || el.textContent.includes('â‚¹')
                ? `₹${current.toLocaleString()}`
                : current;
            if (progress < 1) {
                requestAnimationFrame(step);
            }
        }
        requestAnimationFrame(step);
    });
}

function createCharts() {
    if (!window.finChartData || typeof Chart === 'undefined') {
        return;
    }

    const textColor = getThemeColor('--chart-text');
    const gridColor = getThemeColor('--chart-grid');
    const incomeColor = getThemeColor('--chart-income');
    const expenseColor = getThemeColor('--chart-expense');

    const incomeExpenseCtx = document.getElementById('incomeExpenseChart');
    if (incomeExpenseCtx) {
        chartInstances.push(new Chart(incomeExpenseCtx, {
            type: 'line',
            data: {
                labels: window.finChartData.months,
                datasets: [
                    {
                        label: 'Income',
                        data: window.finChartData.income,
                        borderColor: incomeColor,
                        backgroundColor: getThemeColor('--chart-income-fill'),
                        fill: true,
                        tension: 0.38,
                        pointRadius: 4,
                    },
                    {
                        label: 'Expense',
                        data: window.finChartData.expense,
                        borderColor: expenseColor,
                        backgroundColor: getThemeColor('--chart-expense-fill'),
                        fill: true,
                        tension: 0.38,
                        pointRadius: 4,
                    },
                ],
            },
            options: {
                responsive: true,
                plugins: { legend: { labels: { color: textColor } } },
                scales: {
                    x: { ticks: { color: textColor }, grid: { color: gridColor } },
                    y: { ticks: { color: textColor }, grid: { color: gridColor } },
                },
            },
        }));
    }

    const expenseTrendCtx = document.getElementById('expenseTrendChart');
    if (expenseTrendCtx) {
        chartInstances.push(new Chart(expenseTrendCtx, {
            type: 'bar',
            data: {
                labels: window.finChartData.trendLabels,
                datasets: [{
                    label: 'Expense Trend',
                    data: window.finChartData.trendValues,
                    backgroundColor: expenseColor,
                }],
            },
            options: {
                responsive: true,
                plugins: { legend: { display: false } },
                scales: {
                    x: { ticks: { color: textColor }, grid: { color: gridColor } },
                    y: { ticks: { color: textColor }, grid: { color: gridColor } },
                },
            },
        }));
    }

    const categoryCtx = document.getElementById('categoryChart');
    if (categoryCtx) {
        chartInstances.push(new Chart(categoryCtx, {
            type: 'doughnut',
            data: {
                labels: window.finChartData.categoryLabels,
                datasets: [{
                    data: window.finChartData.categoryValues,
                    backgroundColor: [
                        getThemeColor('--chart-income'),
                        getThemeColor('--accent-strong'),
                        getThemeColor('--warning'),
                        getThemeColor('--chart-expense'),
                        getThemeColor('--accent'),
                        getThemeColor('--success'),
                    ],
                }],
            },
            options: {
                responsive: true,
                plugins: { legend: { labels: { color: textColor } } },
            },
        }));
    }
}

window.addEventListener('load', () => {
    animateCounters();
    createCharts();
});
