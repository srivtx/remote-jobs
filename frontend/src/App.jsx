/*
 * Remote Job Aggregator - Main App
 * Clean Minimal Design with Light/Dark Mode
 */

import React from 'react';
import Header from './components/Header';
import SearchBar from './components/SearchBar';
import FilterPanel from './components/FilterPanel';
import JobList from './components/JobList';
import { Icons } from './components/Icons';
import { useJobs, useFilterOptions } from './hooks/useJobs';
import './index.css';

function App() {
  const { jobs, loading, error, filters, setFilters, refetch } = useJobs();
  const { sources, roleTypes } = useFilterOptions();

  // Handle search input changes
  const handleSearch = (keyword) => {
    setFilters(prev => ({ ...prev, keyword }));
  };

  return (
    <div className="app">
      <Header onFetchComplete={refetch} />

      <main className="main-content">
        <div className="controls">
          <SearchBar
            value={filters.keyword}
            onChange={handleSearch}
          />

          <FilterPanel
            filters={filters}
            onFilterChange={setFilters}
            sources={sources}
            roleTypes={roleTypes}
          />
        </div>

        {!loading && !error && jobs.length > 0 && (
          <div className="results-info">
            Showing {jobs.length} job{jobs.length !== 1 ? 's' : ''}
          </div>
        )}

        <JobList
          jobs={jobs}
          loading={loading}
          error={error}
        />
      </main>

      <footer className="app-footer">
        <div className="footer-content">
          <p className="footer-text">
            Built with FastAPI + React • Auto-updates 2x daily
          </p>
          <div className="footer-links">
            <button className="icon-btn" title="Star on GitHub">
              <Icons.Star />
            </button>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
