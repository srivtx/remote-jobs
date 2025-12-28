/*
 * JobCard Component - Shows contact info for direct applications
 */

import React from 'react';
import { Icons } from './Icons';

function getRelativeTime(dateString) {
    if (!dateString) return 'Recently';

    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)}w ago`;

    return date.toLocaleDateString();
}

function getRoleColor(roleType) {
    const colors = {
        engineering: { bg: '#dbeafe', text: '#1d4ed8' },
        design: { bg: '#fce7f3', text: '#be185d' },
        product: { bg: '#ede9fe', text: '#7c3aed' },
        marketing: { bg: '#dcfce7', text: '#15803d' },
        sales: { bg: '#fef3c7', text: '#b45309' },
        data: { bg: '#cffafe', text: '#0891b2' },
        support: { bg: '#fae8ff', text: '#a21caf' },
        writing: { bg: '#ffedd5', text: '#c2410c' },
        other: { bg: '#f1f5f9', text: '#475569' },
    };
    return colors[roleType] || colors.other;
}

function getInitials(company) {
    if (!company || company === 'Unknown Company') return '?';
    return company
        .split(' ')
        .slice(0, 2)
        .map(word => word[0])
        .join('')
        .toUpperCase();
}

function getLogoGradient(company) {
    const gradients = [
        'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
        'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
        'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
        'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
        'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
    ];
    const hash = company?.split('').reduce((acc, char) => acc + char.charCodeAt(0), 0) || 0;
    return gradients[hash % gradients.length];
}

function getApplicationBadge(type) {
    const badges = {
        email: { label: '📧 Email', color: '#10b981' },
        direct: { label: '🔗 Direct', color: '#6366f1' },
        hn_post: { label: '🍊 YC/HN', color: '#f97316' },
        platform: { label: '🌐 Apply', color: '#64748b' },
    };
    return badges[type] || badges.platform;
}

export default function JobCard({ job }) {
    const roleColor = getRoleColor(job.role_type);
    const appBadge = getApplicationBadge(job.application_type);

    return (
        <article className="job-card">
            {/* Company Logo */}
            <div
                className="company-logo"
                style={{ background: job.logo_url ? '#fff' : getLogoGradient(job.company) }}
            >
                {job.logo_url ? (
                    <img src={job.logo_url} alt={job.company} onError={(e) => {
                        e.target.style.display = 'none';
                        e.target.parentElement.innerHTML = `<span class="logo-initials">${getInitials(job.company)}</span>`;
                    }} />
                ) : (
                    <span className="logo-initials">{getInitials(job.company)}</span>
                )}
            </div>

            {/* Job Content */}
            <div className="job-content">
                <div className="job-header">
                    <div>
                        <h3 className="job-title">{job.title}</h3>
                        <p className="job-company">
                            {job.company}
                            {job.company_url && (
                                <a
                                    href={job.company_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    style={{ marginLeft: '0.5rem', color: 'var(--accent)', textDecoration: 'none' }}
                                    title="Visit company website"
                                >
                                    ↗
                                </a>
                            )}
                        </p>
                    </div>

                    {/* Apply Buttons */}
                    <div style={{ display: 'flex', gap: '0.5rem', flexShrink: 0 }}>
                        {/* Email button if available */}
                        {job.contact_email && (
                            <a
                                href={`mailto:${job.contact_email}`}
                                className="apply-button"
                                style={{ background: '#10b981' }}
                                title={`Email: ${job.contact_email}`}
                            >
                                <Icons.Mail />
                                Email
                            </a>
                        )}

                        {/* Main apply button */}
                        <a
                            href={job.url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="apply-button"
                        >
                            Apply
                            <Icons.ArrowRight />
                        </a>
                    </div>
                </div>

                {/* Meta Tags */}
                <div className="job-meta">
                    <span
                        className="role-badge"
                        style={{ backgroundColor: roleColor.bg, color: roleColor.text }}
                    >
                        {job.role_type}
                    </span>

                    {/* Application type badge */}
                    <span
                        className="meta-tag"
                        style={{
                            background: `${appBadge.color}15`,
                            color: appBadge.color,
                            fontWeight: 500
                        }}
                    >
                        {appBadge.label}
                    </span>

                    <span className="meta-tag">
                        <Icons.Building />
                        {job.source}
                    </span>

                    <span className="meta-tag">
                        <Icons.MapPin />
                        {job.location || 'Remote'}
                    </span>

                    <span className="meta-tag">
                        <Icons.Clock />
                        {getRelativeTime(job.posted_at)}
                    </span>

                    {/* Salary if available */}
                    {job.salary && (
                        <span
                            className="meta-tag"
                            style={{ background: '#dcfce715', color: '#15803d' }}
                        >
                            💰 {job.salary}
                        </span>
                    )}
                </div>

                {/* Contact Email Display */}
                {job.contact_email && (
                    <div style={{
                        marginTop: '0.75rem',
                        padding: '0.5rem 0.75rem',
                        background: 'var(--accent-light)',
                        borderRadius: 'var(--radius-md)',
                        fontSize: '0.8125rem',
                        color: 'var(--accent)',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '0.5rem'
                    }}>
                        <Icons.Mail />
                        <span>Contact: <strong>{job.contact_email}</strong></span>
                    </div>
                )}
            </div>
        </article>
    );
}
