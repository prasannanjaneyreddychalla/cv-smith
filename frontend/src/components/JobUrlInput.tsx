/**
 * Job URL Input Component
 * Allows users to input a job listing URL and scrape the job description
 */

import React, { useState } from 'react';
import { useSession } from '../contexts/SessionContext';
import { apiClient, ScrapeResponse } from '../api/client';

export const JobUrlInput: React.FC = () => {
  const { session, setJobDescription, resetSession, setCurrentStep } = useSession();
  const [jobUrl, setJobUrl] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showResetConfirm, setShowResetConfirm] = useState(false);
  const [scrapeResult, setScrapeResult] = useState<ScrapeResponse | null>(null);

  const isValidUrl = (url: string): boolean => {
    try {
      const parsed = new URL(url);
      return parsed.protocol === 'http:' || parsed.protocol === 'https:';
    } catch {
      return false;
    }
  };

  const handleScrape = async () => {
    // Check if there's an active session
    if (session.hasActiveJob && !showResetConfirm) {
      setShowResetConfirm(true);
      return;
    }

    // Validate URL
    if (!jobUrl.trim()) {
      setError('Please enter a job URL');
      return;
    }

    if (!isValidUrl(jobUrl)) {
      setError('Please enter a valid HTTP or HTTPS URL');
      return;
    }

    setError(null);
    setIsLoading(true);
    setScrapeResult(null);

    try {
      const response = await apiClient.scrapeJob(jobUrl);

      if (response.error) {
        setError(response.error);
      } else if (response.requires_reset) {
        setShowResetConfirm(true);
      } else if (response.job_description) {
        // Success - update session
        setJobDescription(
          response.job_description,
          response.job_title || response.job_description.title,
          response.company || response.job_description.company
        );
        setScrapeResult(response);
        setCurrentStep(2); // Move to next step
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to scrape job listing');
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetAndScrape = async () => {
    setIsLoading(true);
    setError(null);
    try {
      await resetSession();
      setShowResetConfirm(false);
      // Now scrape the new job
      await handleScrape();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to reset session');
      setIsLoading(false);
    }
  };

  const handleCancelReset = () => {
    setShowResetConfirm(false);
  };

  return (
    <div className="bg-surface border border-border rounded-lg p-6">
      <h2 className="text-xl font-semibold text-text-primary mb-4">
        Enter Job Listing URL
      </h2>

      {/* Reset Confirmation Dialog */}
      {showResetConfirm && (
        <div className="mb-4 p-4 bg-white border-2 border-google-red rounded-lg">
          <h3 className="text-lg font-medium text-text-primary mb-2">
            ⚠️ Reset Active Session?
          </h3>
          <p className="text-text-secondary mb-4">
            You have an active job session. Starting a new job will permanently clear all current
            session data (job description, generated CV, and chat history).
          </p>
          <div className="flex gap-3">
            <button
              onClick={handleResetAndScrape}
              disabled={isLoading}
              className="px-4 py-2 bg-google-red text-white rounded hover:bg-opacity-90 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isLoading ? 'Resetting...' : 'Reset and Continue'}
            </button>
            <button
              onClick={handleCancelReset}
              disabled={isLoading}
              className="px-4 py-2 bg-surface text-text-primary border border-border rounded hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* URL Input */}
      <div className="mb-4">
        <input
          type="text"
          value={jobUrl}
          onChange={(e) => setJobUrl(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && !isLoading && handleScrape()}
          placeholder="https://example.com/jobs/senior-software-engineer"
          disabled={isLoading}
          className="w-full px-4 py-2 border border-border rounded focus:outline-none focus:ring-2 focus:ring-google-blue disabled:bg-gray-100 disabled:cursor-not-allowed"
        />
      </div>

      {/* Scrape Button */}
      <button
        onClick={handleScrape}
        disabled={isLoading || !jobUrl.trim()}
        className="w-full px-6 py-3 bg-google-blue text-white rounded font-medium hover:bg-google-blue-hover disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
      >
        {isLoading ? (
          <span className="flex items-center justify-center">
            <svg
              className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              ></circle>
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              ></path>
            </svg>
            Scraping...
          </span>
        ) : (
          'Scrape Job Description'
        )}
      </button>

      {/* Error Display */}
      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-google-red rounded text-google-red text-sm">
          {error}
        </div>
      )}

      {/* Success Status */}
      {scrapeResult && scrapeResult.job_description && (
        <div className="mt-4 p-4 bg-green-50 border border-google-green rounded">
          <div className="flex items-start">
            <span className="text-google-green mr-2">✓</span>
            <div className="flex-1">
              <p className="text-google-green font-medium mb-2">
                Job description scraped successfully
              </p>
              <div className="text-text-primary text-sm space-y-1">
                <p>
                  <span className="font-medium">Job Title:</span>{' '}
                  {scrapeResult.job_description.title}
                </p>
                <p>
                  <span className="font-medium">Company:</span>{' '}
                  {scrapeResult.job_description.company}
                </p>
              </div>

              {/* Job Description Preview */}
              <details className="mt-3">
                <summary className="cursor-pointer text-google-blue hover:underline text-sm">
                  View job description preview
                </summary>
                <div className="mt-2 p-3 bg-white border border-border rounded text-sm max-h-64 overflow-y-auto">
                  {scrapeResult.job_description.responsibilities.length > 0 && (
                    <div className="mb-3">
                      <p className="font-medium text-text-primary mb-1">Responsibilities:</p>
                      <ul className="list-disc list-inside text-text-secondary space-y-1">
                        {scrapeResult.job_description.responsibilities.slice(0, 5).map((resp, idx) => (
                          <li key={idx}>{resp}</li>
                        ))}
                        {scrapeResult.job_description.responsibilities.length > 5 && (
                          <li className="text-text-secondary italic">
                            ... and {scrapeResult.job_description.responsibilities.length - 5} more
                          </li>
                        )}
                      </ul>
                    </div>
                  )}

                  {scrapeResult.job_description.required_qualifications.length > 0 && (
                    <div className="mb-3">
                      <p className="font-medium text-text-primary mb-1">Required Qualifications:</p>
                      <ul className="list-disc list-inside text-text-secondary space-y-1">
                        {scrapeResult.job_description.required_qualifications.slice(0, 5).map((qual, idx) => (
                          <li key={idx}>{qual}</li>
                        ))}
                        {scrapeResult.job_description.required_qualifications.length > 5 && (
                          <li className="text-text-secondary italic">
                            ... and {scrapeResult.job_description.required_qualifications.length - 5} more
                          </li>
                        )}
                      </ul>
                    </div>
                  )}

                  {scrapeResult.job_description.preferred_qualifications.length > 0 && (
                    <div>
                      <p className="font-medium text-text-primary mb-1">Preferred Qualifications:</p>
                      <ul className="list-disc list-inside text-text-secondary space-y-1">
                        {scrapeResult.job_description.preferred_qualifications.slice(0, 3).map((qual, idx) => (
                          <li key={idx}>{qual}</li>
                        ))}
                        {scrapeResult.job_description.preferred_qualifications.length > 3 && (
                          <li className="text-text-secondary italic">
                            ... and {scrapeResult.job_description.preferred_qualifications.length - 3} more
                          </li>
                        )}
                      </ul>
                    </div>
                  )}
                </div>
              </details>
            </div>
          </div>
        </div>
      )}

      {/* Status Message */}
      {!isLoading && !error && !scrapeResult && (
        <p className="mt-4 text-text-secondary text-sm">
          Status: Ready to scrape
        </p>
      )}
    </div>
  );
};
