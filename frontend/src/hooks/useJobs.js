/*
 * Remote Job Aggregator - Custom Hooks
 * =====================================
 * Custom hooks encapsulate reusable logic.
 * useJobs handles all job fetching and filtering.
 */

import { useState, useEffect, useCallback, useRef } from 'react';

// Backend API URL - change this if deploying
const API_URL = 'http://localhost:8000';

/**
 * Custom hook for fetching and filtering jobs.
 * 
 * Usage:
 *   const { jobs, loading, error, filters, setFilters, refetch } = useJobs();
 */
export function useJobs() {
    const [jobs, setJobs] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [filters, setFilters] = useState({
        keyword: '',
        role_type: '',
        source: '',
    });

    // Use ref to track if initial fetch happened
    const hasFetched = useRef(false);
    // Use ref to store current filters for comparison
    const filtersRef = useRef(filters);

    // Fetch jobs from the API
    const fetchJobs = useCallback(async (currentFilters) => {
        setLoading(true);
        setError(null);

        try {
            // Build query string from filters
            const params = new URLSearchParams();
            if (currentFilters.keyword) params.append('keyword', currentFilters.keyword);
            if (currentFilters.role_type) params.append('role_type', currentFilters.role_type);
            if (currentFilters.source) params.append('source', currentFilters.source);
            params.append('limit', '100');

            const response = await fetch(`${API_URL}/jobs?${params}`);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            setJobs(data);
        } catch (err) {
            setError(err.message);
            console.error('Error fetching jobs:', err);
        } finally {
            setLoading(false);
        }
    }, []);

    // Initial fetch on mount
    useEffect(() => {
        if (!hasFetched.current) {
            hasFetched.current = true;
            fetchJobs(filters);
        }
    }, [fetchJobs, filters]);

    // Fetch when filters change (with debounce check)
    useEffect(() => {
        // Skip if this is the first render
        if (!hasFetched.current) return;

        // Check if filters actually changed
        const prevFilters = filtersRef.current;
        if (
            prevFilters.keyword === filters.keyword &&
            prevFilters.role_type === filters.role_type &&
            prevFilters.source === filters.source
        ) {
            return;
        }

        filtersRef.current = filters;
        fetchJobs(filters);
    }, [filters, fetchJobs]);

    const refetch = useCallback(() => {
        fetchJobs(filtersRef.current);
    }, [fetchJobs]);

    return {
        jobs,
        loading,
        error,
        filters,
        setFilters,
        refetch,
    };
}


/**
 * Hook to fetch filter options (sources and role types)
 */
export function useFilterOptions() {
    const [sources, setSources] = useState([]);
    const [roleTypes, setRoleTypes] = useState([]);

    useEffect(() => {
        const fetchOptions = async () => {
            try {
                const [sourcesRes, rolesRes] = await Promise.all([
                    fetch(`${API_URL}/sources`),
                    fetch(`${API_URL}/role-types`),
                ]);

                if (sourcesRes.ok) {
                    setSources(await sourcesRes.json());
                }
                if (rolesRes.ok) {
                    setRoleTypes(await rolesRes.json());
                }
            } catch (err) {
                console.error('Error fetching filter options:', err);
            }
        };

        fetchOptions();
    }, []);

    return { sources, roleTypes };
}

/**
 * Hook to trigger a manual job fetch
 */
export function useTriggerFetch() {
    const [fetching, setFetching] = useState(false);
    const [result, setResult] = useState(null);

    const triggerFetch = async () => {
        setFetching(true);
        setResult(null);

        try {
            const response = await fetch(`${API_URL}/jobs/fetch`, {
                method: 'POST',
            });

            if (response.ok) {
                const data = await response.json();
                setResult(data);
            }
        } catch (err) {
            console.error('Error triggering fetch:', err);
        } finally {
            setFetching(false);
        }
    };

    return { triggerFetch, fetching, result };
}

/**
 * Hook to get job statistics
 */
export function useStats() {
    const [stats, setStats] = useState(null);

    useEffect(() => {
        const fetchStats = async () => {
            try {
                const response = await fetch(`${API_URL}/stats`);
                if (response.ok) {
                    setStats(await response.json());
                }
            } catch (err) {
                console.error('Error fetching stats:', err);
            }
        };

        fetchStats();
    }, []);

    return stats;
}
