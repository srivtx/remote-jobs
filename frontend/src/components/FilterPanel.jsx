/*
 * FilterPanel Component - Chip-style filters
 */

import React from 'react';
import { Icons } from './Icons';

export default function FilterPanel({
    filters,
    onFilterChange,
    sources,
    roleTypes
}) {
    const handleChange = (key, value) => {
        onFilterChange({
            ...filters,
            [key]: value,
        });
    };

    const hasFilters = filters.role_type || filters.source || filters.keyword;

    return (
        <div className="filter-panel">
            {/* Role Type Dropdown */}
            <div className="filter-group">
                <select
                    value={filters.role_type}
                    onChange={(e) => handleChange('role_type', e.target.value)}
                >
                    <option value="">All Roles</option>
                    {roleTypes.map(role => (
                        <option key={role} value={role}>
                            {role.charAt(0).toUpperCase() + role.slice(1)}
                        </option>
                    ))}
                </select>
            </div>

            {/* Source Dropdown */}
            <div className="filter-group">
                <select
                    value={filters.source}
                    onChange={(e) => handleChange('source', e.target.value)}
                >
                    <option value="">All Sources</option>
                    {sources.map(source => (
                        <option key={source} value={source}>
                            {source}
                        </option>
                    ))}
                </select>
            </div>

            {/* Clear Filters */}
            {hasFilters && (
                <button
                    className="clear-filters-button"
                    onClick={() => onFilterChange({ keyword: '', role_type: '', source: '' })}
                >
                    <Icons.X />
                    Clear filters
                </button>
            )}
        </div>
    );
}
