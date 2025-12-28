/*
 * Header Component - Clean Minimal Design
 */

import React, { useState, useEffect } from 'react';
import { useStats, useTriggerFetch } from '../hooks/useJobs';
import { Icons } from './Icons';

export default function Header({ onFetchComplete }) {
    const stats = useStats();
    const { triggerFetch, fetching, result } = useTriggerFetch();
    const [theme, setTheme] = useState('dark');
    const [currentTime, setCurrentTime] = useState(new Date());

    // Update time every minute
    useEffect(() => {
        const timer = setInterval(() => setCurrentTime(new Date()), 60000);
        return () => clearInterval(timer);
    }, []);

    // Theme toggle
    useEffect(() => {
        document.documentElement.setAttribute('data-theme', theme);
    }, [theme]);

    const toggleTheme = () => {
        setTheme(prev => prev === 'dark' ? 'light' : 'dark');
    };

    const handleFetch = async () => {
        await triggerFetch();
        if (onFetchComplete) {
            // Add delay to let the database update
            setTimeout(() => onFetchComplete(), 500);
        }
    };

    const formatTime = (date) => {
        return date.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit',
            hour12: false
        });
    };

    return (
        <>
            {/* Top Bar */}
            <header className="app-header">
                <div className="header-left">
                    <span className="local-time">Local time {formatTime(currentTime)}</span>
                </div>
                <button className="theme-toggle" onClick={toggleTheme}>
                    {theme === 'dark' ? <Icons.Sun /> : <Icons.Moon />}
                    <span>{theme === 'dark' ? 'Light' : 'Dark'}</span>
                </button>
            </header>

            {/* Profile Section */}
            <section className="profile-section">
                <div className="profile-avatar">🌍</div>
                <div className="profile-info">
                    <h1>
                        Remote Jobs
                        <span className="status-badge">
                            <span className="status-dot"></span>
                            Live
                        </span>
                    </h1>
                    <p className="profile-subtitle">Find your next remote opportunity</p>
                    <div className="profile-actions">
                        <button className="icon-btn" title="GitHub">
                            <Icons.GitHub />
                        </button>
                        <button className="icon-btn" title="Email">
                            <Icons.Mail />
                        </button>
                    </div>
                </div>
            </section>

            {/* Stats Row */}
            <div className="stats-row">
                <div className="stat-card">
                    <div className="stat-value">{stats?.total_jobs || 0}</div>
                    <div className="stat-label">Total Jobs</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats?.by_source ? Object.keys(stats.by_source).length : 0}</div>
                    <div className="stat-label">Sources</div>
                </div>
                <div className="stat-card">
                    <div className="stat-value">{stats?.by_role_type ? Object.keys(stats.by_role_type).length : 0}</div>
                    <div className="stat-label">Categories</div>
                </div>
            </div>

            {/* Section Header */}
            <div className="section-header">
                <h2 className="section-title">Latest Jobs</h2>
                <button
                    className={`fetch-btn ${fetching ? 'loading' : ''}`}
                    onClick={handleFetch}
                    disabled={fetching}
                >
                    <Icons.Refresh />
                    {fetching ? 'Fetching...' : 'Refresh Jobs'}
                </button>
            </div>

            {/* Fetch Result Toast */}
            {result && (
                <div style={{
                    padding: '0.75rem 1rem',
                    background: 'var(--accent-light)',
                    color: 'var(--accent)',
                    borderRadius: 'var(--radius-md)',
                    fontSize: '0.875rem',
                    marginBottom: 'var(--spacing-md)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem',
                }}>
                    ✓ Found {result.new_jobs_count} new jobs from {result.total_fetched} checked
                </div>
            )}
        </>
    );
}
