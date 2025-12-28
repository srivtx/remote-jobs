/*
 * JobList Component - Clean Design
 */

import React from 'react';
import JobCard from './JobCard';

export default function JobList({ jobs, loading, error }) {
    // Loading state
    if (loading) {
        return (
            <div className="loading-container">
                <div className="loading-spinner"></div>
                <p className="state-message">Loading jobs...</p>
            </div>
        );
    }

    // Error state
    if (error) {
        return (
            <div className="error-container">
                <div className="state-icon">⚠️</div>
                <h3 className="state-title">Unable to load jobs</h3>
                <p className="state-message">{error}</p>
                <p className="error-hint">
                    Make sure the backend is running at <code>localhost:8000</code>
                </p>
            </div>
        );
    }

    // Empty state
    if (jobs.length === 0) {
        return (
            <div className="empty-container">
                <div className="state-icon">🔍</div>
                <h3 className="state-title">No jobs found</h3>
                <p className="state-message">Try adjusting your search filters or fetch new jobs.</p>
            </div>
        );
    }

    // Job list
    return (
        <div className="jobs-list">
            {jobs.map(job => (
                <JobCard key={job.id} job={job} />
            ))}
        </div>
    );
}
