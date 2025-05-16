/**
 * Multi-Agent AI Orchestration System - Frontend JavaScript
 * 
 * This script handles:
 * - User interactions with the GUI
 * - API calls to the Flask backend
 * - Dynamic DOM updates
 */

// DOM Elements
const initialRequestTextarea = document.getElementById('initial-request');
const pmQuestionsDiv = document.getElementById('pm-questions');
const userAnswersTextarea = document.getElementById('user-answers');
const architectOutputDiv = document.getElementById('architect-output');
const dependenciesOutputDiv = document.getElementById('dependencies-output');
const statusMessageDiv = document.getElementById('status-message');
const providerBadge = document.getElementById('provider-badge');

// Sections
const inputArea = document.getElementById('input-area');
const pmInteractionArea = document.getElementById('pm-interaction-area');
const resultsArea = document.getElementById('results-area');

// Buttons
const loadExampleBtn = document.getElementById('load-example-btn');
const clearRequestBtn = document.getElementById('clear-request-btn');
const startProjectBtn = document.getElementById('start-project-btn');
const clearAnswersBtn = document.getElementById('clear-answers-btn');
const submitAnswersBtn = document.getElementById('submit-answers-btn');
const copyOutputBtn = document.getElementById('copy-output-btn');
const newProjectBtn = document.getElementById('new-project-btn');

// Tab buttons
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// API base URL (change if needed)
const API_BASE_URL = '';

/**
 * Initialize the application
 */
function init() {
    // Check API connection and get provider info
    checkApiConnection();
    
    // Set up event listeners
    setupEventListeners();
}

/**
 * Check API connection and get provider info
 */
async function checkApiConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/project_state`);
        if (response.ok) {
            const data = await response.json();
            updateProviderBadge('Connected');
            
            // If there's existing project state, restore it
            if (data.success && data.data.initial_request) {
                restoreProjectState(data.data);
            }
        } else {
            updateProviderBadge('API Error', true);
        }
    } catch (error) {
        console.error('API connection error:', error);
        updateProviderBadge('Connection Error', true);
    }
}

/**
 * Update the provider badge
 */
function updateProviderBadge(text, isError = false) {
    providerBadge.textContent = text;
    
    if (isError) {
        providerBadge.style.backgroundColor = 'var(--danger-color)';
    } else {
        providerBadge.style.backgroundColor = 'var(--success-color)';
    }
}

/**
 * Restore project state from saved data
 */
function restoreProjectState(state) {
    // Restore initial request
    if (state.initial_request) {
        initialRequestTextarea.value = state.initial_request;
    }
    
    // Restore PM questions
    if (state.pm_questions) {
        pmQuestionsDiv.textContent = state.pm_questions;
        pmInteractionArea.classList.remove('hidden');
    }
    
    // Restore user answers
    if (state.user_answers) {
        userAnswersTextarea.value = state.user_answers;
    }
    
    // Restore architect output
    if (state.architect_output) {
        architectOutputDiv.textContent = state.architect_output;
        resultsArea.classList.remove('hidden');
    }
    
    // Restore dependencies
    if (state.dependencies && state.dependencies.length > 0) {
        dependenciesOutputDiv.textContent = state.dependencies.join('\n');
    }
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // Load example button
    loadExampleBtn.addEventListener('click', loadExampleRequest);
    
    // Clear request button
    clearRequestBtn.addEventListener('click', () => {
        initialRequestTextarea.value = '';
    });
    
    // Start project button
    startProjectBtn.addEventListener('click', handleStartProject);
    
    // Clear answers button
    clearAnswersBtn.addEventListener('click', () => {
        userAnswersTextarea.value = '';
    });
    
    // Submit answers button
    submitAnswersBtn.addEventListener('click', handleSubmitAnswers);
    
    // Copy output button
    copyOutputBtn.addEventListener('click', copyOutputToClipboard);
    
    // New project button
    newProjectBtn.addEventListener('click', startNewProject);
    
    // Tab buttons
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            // Remove active class from all buttons and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked button and corresponding content
            button.classList.add('active');
            const tabId = button.getAttribute('data-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });
}

/**
 * Load an example project request
 */
function loadExampleRequest() {
    initialRequestTextarea.value = 
        "I want to build a recipe sharing application where users can upload, " +
        "search, and rate recipes. The app should allow filtering by ingredients " +
        "and dietary restrictions. Users should be able to create accounts, save " +
        "favorite recipes, and leave comments.";
}

/**
 * Handle the start project button click
 */
async function handleStartProject() {
    const initialRequest = initialRequestTextarea.value.trim();
    
    if (!initialRequest) {
        updateStatus('Please enter a project request', true);
        return;
    }
    
    updateStatus('Processing initial request...');
    startProjectBtn.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/start_project`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                initial_request: initialRequest
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display PM questions
            pmQuestionsDiv.textContent = data.data.pm_questions;
            pmInteractionArea.classList.remove('hidden');
            
            // Scroll to PM interaction area
            pmInteractionArea.scrollIntoView({ behavior: 'smooth' });
            
            updateStatus('PM questions generated. Please provide your answers.');
        } else {
            updateStatus(`Error: ${data.error}`, true);
        }
    } catch (error) {
        console.error('API error:', error);
        updateStatus('Error connecting to the server. Please try again.', true);
    } finally {
        startProjectBtn.disabled = false;
    }
}

/**
 * Handle the submit answers button click
 */
async function handleSubmitAnswers() {
    const userAnswers = userAnswersTextarea.value.trim();
    
    if (!userAnswers) {
        updateStatus('Please provide answers to the PM\'s questions', true);
        return;
    }
    
    updateStatus('Processing your answers...');
    submitAnswersBtn.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE_URL}/api/submit_answers`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_answers: userAnswers
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Display architect output
            architectOutputDiv.textContent = data.data.architect_output;
            
            // Display dependencies
            if (data.data.dependencies && data.data.dependencies.length > 0) {
                dependenciesOutputDiv.textContent = data.data.dependencies.join('\n');
            } else {
                dependenciesOutputDiv.textContent = 'No dependencies found.';
            }
            
            // Show results area
            resultsArea.classList.remove('hidden');
            
            // Scroll to results area
            resultsArea.scrollIntoView({ behavior: 'smooth' });
            
            updateStatus('System Architect design generated.');
        } else {
            updateStatus(`Error: ${data.error}`, true);
        }
    } catch (error) {
        console.error('API error:', error);
        updateStatus('Error connecting to the server. Please try again.', true);
    } finally {
        submitAnswersBtn.disabled = false;
    }
}

/**
 * Copy the architect output to clipboard
 */
function copyOutputToClipboard() {
    const outputText = architectOutputDiv.textContent;
    
    if (!outputText) {
        updateStatus('No output to copy', true);
        return;
    }
    
    navigator.clipboard.writeText(outputText)
        .then(() => {
            updateStatus('Output copied to clipboard');
        })
        .catch(err => {
            console.error('Failed to copy text: ', err);
            updateStatus('Failed to copy to clipboard', true);
        });
}

/**
 * Start a new project
 */
async function startNewProject() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/reset`, {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Clear all inputs and outputs
            initialRequestTextarea.value = '';
            pmQuestionsDiv.textContent = '';
            userAnswersTextarea.value = '';
            architectOutputDiv.textContent = '';
            dependenciesOutputDiv.textContent = '';
            
            // Hide sections
            pmInteractionArea.classList.add('hidden');
            resultsArea.classList.add('hidden');
            
            // Scroll to top
            window.scrollTo({ top: 0, behavior: 'smooth' });
            
            updateStatus('Ready for a new project');
        } else {
            updateStatus(`Error: ${data.error}`, true);
        }
    } catch (error) {
        console.error('API error:', error);
        updateStatus('Error connecting to the server. Please try again.', true);
    }
}

/**
 * Update the status message
 */
function updateStatus(message, isError = false) {
    statusMessageDiv.textContent = message;
    
    if (isError) {
        statusMessageDiv.classList.add('error');
        statusMessageDiv.classList.remove('success');
    } else {
        statusMessageDiv.classList.remove('error');
        statusMessageDiv.classList.add('success');
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', init);