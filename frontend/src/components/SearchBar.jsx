/*
 * SearchBar Component - Clean Design
 */

import React, { useState, useEffect } from 'react';
import { Icons } from './Icons';

export default function SearchBar({ value, onChange }) {
    const [inputValue, setInputValue] = useState(value);

    // Debounce: wait 300ms after user stops typing
    useEffect(() => {
        const timer = setTimeout(() => {
            onChange(inputValue);
        }, 300);

        return () => clearTimeout(timer);
    }, [inputValue, onChange]);

    // Sync with external changes
    useEffect(() => {
        setInputValue(value);
    }, [value]);

    return (
        <div className="search-bar">
            <span className="search-icon">
                <Icons.Search />
            </span>
            <input
                type="text"
                placeholder="Search jobs by title, company, or keywords..."
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
            />
            {inputValue && (
                <button
                    className="clear-button"
                    onClick={() => setInputValue('')}
                    aria-label="Clear search"
                >
                    <Icons.X />
                </button>
            )}
        </div>
    );
}
