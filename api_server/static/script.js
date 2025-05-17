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
const tasksListDiv = document.getElementById('tasks-list');
const codeSnippetsDiv = document.getElementById('code-snippets');
const designSpecsDiv = document.getElementById('design-specs');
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
const openVSCodeBtn = document.getElementById('open-vscode-btn');
const newProjectBtn = document.getElementById('new-project-btn');

// Tab buttons
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');

// API base URL (change if needed)
const API_BASE_URL = '';

// Number of example project requests (update this if you add/remove examples)
const EXAMPLE_COUNT = 13;

/**
 * Initialize the application
 */
function init() {
    // Check API connection and get provider info
    checkApiConnection();
    
    // Set up event listeners
    setupEventListeners();
    
    // Initialize the example button text
    document.getElementById('load-example-btn').textContent = `Cycle Examples (${EXAMPLE_COUNT})`;
}

/**
 * Check API connection and get provider info
 */
async function checkApiConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/project/state`);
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
    } else if (state.questions) {
        pmQuestionsDiv.textContent = state.questions;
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
    
    // Display tasks if available
    if (state.tasks && state.tasks.length > 0) {
        displayTasks(state.tasks);
        displayCodeSnippets(state.tasks);
        displayDesignSpecs(state.tasks);
        resultsArea.classList.remove('hidden');
    }
    
    // Show deadlock warning if detected
    if (state.deadlock_detected) {
        updateStatus('⚠️ Deadlock detected in task dependencies!', true);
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
        // Reset the example index
        initialRequestTextarea.removeAttribute('data-example-index');
        // Reset the button text
        loadExampleBtn.textContent = `Cycle Examples (${EXAMPLE_COUNT})`;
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
    
    // Open VSCode button
    openVSCodeBtn.addEventListener('click', openVSCodeEditor);
    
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
    // Array of example project requests
    const exampleRequests = [
        "I want to build a recipe sharing application where users can upload, " +
        "search, and rate recipes. The app should allow filtering by ingredients " +
        "and dietary restrictions. Users should be able to create accounts, save " +
        "favorite recipes, and leave comments.",
        
        "Create a task management system for small teams with features like task assignment, " +
        "due dates, priority levels, and progress tracking. Include a dashboard that shows " +
        "team performance metrics and upcoming deadlines.",
        
        "Build a personal finance tracker that helps users monitor their spending habits, " +
        "set budgets, and visualize their financial data. Include features for categorizing " +
        "transactions, setting savings goals, and generating monthly reports.",
        
        "Develop a language learning application with flashcards, quizzes, and progress tracking. " +
        "Users should be able to create custom study sets, practice pronunciation, and compete " +
        "with friends through leaderboards.",
        
        "Create a fitness tracking app that allows users to log workouts, track nutrition, " +
        "and set fitness goals. Include features for creating custom workout routines, " +
        "monitoring progress with charts, and sharing achievements on social media.",
        
        "Build an e-commerce platform for local artisans to sell handmade products. " +
        "Include features for product listings, shopping cart, secure checkout, " +
        "customer reviews, and seller analytics dashboard.",
        
        "Develop a weather application that provides detailed forecasts, severe weather alerts, " +
        "and historical weather data. Include features like interactive maps, hourly predictions, " +
        "and customizable notification settings.",
        
        "Create a social media platform for book lovers where users can track their reading progress, " +
        "write reviews, join virtual book clubs, and discover new books based on their preferences.",
        
        "Build a project management tool for freelance developers with time tracking, " +
        "client management, invoice generation, and project milestone tracking.",
        
        "Develop a travel planning application that helps users create itineraries, " +
        "find local attractions, track expenses, and share their experiences with friends.",
        
        "Create a home inventory management system that helps users catalog their belongings, " +
        "track warranties, estimate values for insurance purposes, and manage maintenance schedules.",
        
        "Build a collaborative document editor with real-time editing, version history, " +
        "commenting, and permission controls for team projects.",
        
        "Develop a mental health tracking app that allows users to journal their thoughts, " +
        "track mood patterns, practice guided meditation, and set wellness goals."
    ];
    
    // Get the current example or default to -1
    let currentExampleIndex = parseInt(initialRequestTextarea.getAttribute('data-example-index') || '-1');
    
    // Move to the next example
    currentExampleIndex = (currentExampleIndex + 1) % exampleRequests.length;
    
    // Update the textarea with the new example
    initialRequestTextarea.value = exampleRequests[currentExampleIndex];
    
    // Store the current index as a data attribute
    initialRequestTextarea.setAttribute('data-example-index', currentExampleIndex.toString());
    
    // Update the button text to show which example is displayed
    loadExampleBtn.textContent = `Example ${currentExampleIndex + 1}/${exampleRequests.length}`;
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
        const response = await fetch(`${API_BASE_URL}/api/project/init`, {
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
            pmQuestionsDiv.textContent = data.data.questions;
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
        const response = await fetch(`${API_BASE_URL}/api/project/process_answers`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_answers: userAnswers
            })
        });
        
        const data = await response.json();
        
        // Log the response data for debugging
        console.log('Response data:', data);
        
        if (data.success) {
            // Process and display tasks
            const tasks = data.data.tasks || [];
            
            // Log tasks for debugging
            console.log('Tasks:', tasks);
            
            // Get the architect output from the response data
            const architectOutput = data.data.architect_output || '';
            console.log('Architect output:', architectOutput);
            
            if (architectOutput) {
                architectOutputDiv.textContent = architectOutput;
            } else {
                // Find the System Architect task
                const saTask = tasks.find(task => task.agent === 'System_Architect' && task.status === 'completed');
                console.log('System Architect task:', saTask);
                
                if (saTask) {
                    architectOutputDiv.textContent = saTask.output_content || 'No content available';
                } else {
                    // Try to find any task with System_Architect in the name
                    const anyArchitectTask = tasks.find(task => 
                        task.agent && task.agent.includes('Architect') && 
                        task.status === 'completed' && 
                        task.output_content
                    );
                    
                    if (anyArchitectTask) {
                        architectOutputDiv.textContent = anyArchitectTask.output_content;
                    } else {
                        architectOutputDiv.textContent = 'System Architect output not available. Please check the server logs.';
                    }
                }
            }
            
            // Display all tasks
            displayTasks(tasks);
            
            // Display code snippets from Backend Developer and Frontend Developer
            displayCodeSnippets(tasks);
            
            // Display design specs from UI/UX Designer
            displayDesignSpecs(tasks);
            
            // Show results area
            resultsArea.classList.remove('hidden');
            
            // Scroll to results area
            resultsArea.scrollIntoView({ behavior: 'smooth' });
            
            // Check for deadlock
            if (data.data.deadlock_detected) {
                updateStatus('⚠️ Deadlock detected in task dependencies!', true);
            } else {
                updateStatus('All tasks completed. Check the tabs for outputs.');
            }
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
 * Display tasks in the tasks list
 */
function displayTasks(tasks) {
    tasksListDiv.innerHTML = '';
    
    if (!tasks || tasks.length === 0) {
        tasksListDiv.textContent = 'No tasks available.';
        return;
    }
    
    // Check for deadlock
    if (tasks.deadlock_detected) {
        const deadlockDiv = document.createElement('div');
        deadlockDiv.className = 'deadlock-warning';
        deadlockDiv.innerHTML = `
            <h3>⚠️ Deadlock Detected</h3>
            <p>${tasks.deadlock_info?.message || 'There are pending/blocked tasks but no tasks are ready to process.'}</p>
        `;
        tasksListDiv.appendChild(deadlockDiv);
    }
    
    // Add a summary section
    const summaryDiv = document.createElement('div');
    summaryDiv.className = 'tasks-summary';
    
    // Count tasks by agent and status
    const agentCounts = {};
    const statusCounts = {
        'pending': 0,
        'ready_to_process': 0,
        'processing': 0,
        'completed': 0,
        'error': 0,
        'blocked': 0,
        'needs_ui_ux_input': 0
    };
    
    tasks.forEach(task => {
        // Count by agent
        if (!agentCounts[task.agent]) {
            agentCounts[task.agent] = 0;
        }
        agentCounts[task.agent]++;
        
        // Count by status
        if (statusCounts.hasOwnProperty(task.status)) {
            statusCounts[task.status]++;
        }
    });
    
    // Create summary text
    let summaryText = '<h3>Task Summary</h3><ul>';
    for (const [agent, count] of Object.entries(agentCounts)) {
        summaryText += `<li>${agent}: ${count} task(s)</li>`;
    }
    summaryText += '</ul>';
    
    summaryText += '<ul class="status-summary">';
    for (const [status, count] of Object.entries(statusCounts)) {
        if (count > 0) {
            summaryText += `<li><span class="status-badge status-${status}">${status}</span>: ${count}</li>`;
        }
    }
    summaryText += '</ul>';
    
    summaryDiv.innerHTML = summaryText;
    tasksListDiv.appendChild(summaryDiv);
    
    // Create task table
    const taskTable = document.createElement('table');
    taskTable.className = 'tasks-table';
    
    // Create table header
    const tableHeader = document.createElement('thead');
    tableHeader.innerHTML = `
        <tr>
            <th>ID</th>
            <th>Agent</th>
            <th>Description</th>
            <th>Status</th>
            <th>Dependencies</th>
        </tr>
    `;
    taskTable.appendChild(tableHeader);
    
    // Create table body
    const tableBody = document.createElement('tbody');
    
    tasks.forEach(task => {
        const row = document.createElement('tr');
        row.className = `task-status-${task.status}`;
        
        // Format dependencies
        let dependenciesHtml = '';
        if (task.depends_on && task.depends_on.length > 0) {
            dependenciesHtml = task.depends_on.map(depId => {
                const depTask = tasks.find(t => t.id === depId);
                const statusClass = depTask ? depTask.status : 'unknown';
                return `<span class="dependency-badge status-${statusClass}" title="Depends on task ${depId}">${depId}</span>`;
            }).join(' ');
        } else {
            dependenciesHtml = '<span class="no-dependencies">None</span>';
        }
        
        row.innerHTML = `
            <td>${task.id}</td>
            <td>${task.agent}</td>
            <td>${task.description}</td>
            <td><span class="status-badge status-${task.status}">${task.status}</span></td>
            <td>${dependenciesHtml}</td>
        `;
        
        tableBody.appendChild(row);
    });
    
    taskTable.appendChild(tableBody);
    tasksListDiv.appendChild(taskTable);
}

/**
 * Display code snippets from Backend and Frontend Developer tasks
 */
function displayCodeSnippets(tasks) {
    codeSnippetsDiv.innerHTML = '';
    
    // First, display System Architect output if available
    const saTask = tasks.find(task => 
        task.agent === 'System_Architect' && 
        task.status === 'completed' && 
        task.output_content
    );
    
    if (saTask) {
        const saHeader = document.createElement('h2');
        saHeader.textContent = 'System Architecture';
        saHeader.className = 'code-section-header';
        codeSnippetsDiv.appendChild(saHeader);
        
        const snippetContainer = document.createElement('div');
        snippetContainer.className = 'code-snippet-container';
        
        const snippetHeader = document.createElement('h3');
        snippetHeader.textContent = saTask.description;
        snippetContainer.appendChild(snippetHeader);
        
        const snippetCode = document.createElement('pre');
        snippetCode.className = 'code-block';
        snippetCode.textContent = saTask.output_content;
        snippetContainer.appendChild(snippetCode);
        
        codeSnippetsDiv.appendChild(snippetContainer);
    }
    
    // Then display code from Backend and Frontend developers
    const codeTasks = tasks.filter(task => 
        (task.agent === 'Backend_Developer' || task.agent === 'Frontend_Developer') && 
        task.status === 'completed' && 
        task.output_content
    );
    
    if (codeTasks.length === 0 && !saTask) {
        codeSnippetsDiv.textContent = 'No code snippets available.';
        return;
    }
    
    // Group tasks by agent type
    const backendTasks = codeTasks.filter(task => task.agent === 'Backend_Developer');
    const frontendTasks = codeTasks.filter(task => task.agent === 'Frontend_Developer');
    
    // Add VSCode links if available
    if (backendTasks.some(task => task.vscode_url) || frontendTasks.some(task => task.vscode_url)) {
        const vscodeLinkDiv = document.createElement('div');
        vscodeLinkDiv.className = 'vscode-integration';
        vscodeLinkDiv.innerHTML = '<h2>VSCode Integration</h2><p>Open the code in VSCode for a better development experience:</p>';
        
        if (backendTasks.some(task => task.vscode_url)) {
            const backendLink = document.createElement('a');
            backendLink.href = backendTasks.find(task => task.vscode_url).vscode_url;
            backendLink.target = '_blank';
            backendLink.className = 'vscode-link';
            backendLink.textContent = 'Open Backend Code in VSCode';
            vscodeLinkDiv.appendChild(backendLink);
        }
        
        if (frontendTasks.some(task => task.vscode_url)) {
            const frontendLink = document.createElement('a');
            frontendLink.href = frontendTasks.find(task => task.vscode_url).vscode_url;
            frontendLink.target = '_blank';
            frontendLink.className = 'vscode-link';
            frontendLink.textContent = 'Open Frontend Code in VSCode';
            vscodeLinkDiv.appendChild(frontendLink);
        }
        
        codeSnippetsDiv.appendChild(vscodeLinkDiv);
    }
    
    // Display backend code snippets
    if (backendTasks.length > 0) {
        const backendHeader = document.createElement('h2');
        backendHeader.textContent = 'Backend Code';
        backendHeader.className = 'code-section-header';
        codeSnippetsDiv.appendChild(backendHeader);
        
        backendTasks.forEach(task => {
            const snippetContainer = document.createElement('div');
            snippetContainer.className = 'code-snippet-container';
            
            const snippetHeader = document.createElement('h3');
            snippetHeader.textContent = task.description;
            snippetContainer.appendChild(snippetHeader);
            
            // Create IDE-like code editor
            const snippetCode = document.createElement('div');
            snippetCode.className = 'code-editor-container';
            
            // Create toolbar
            const editorToolbar = document.createElement('div');
            editorToolbar.className = 'editor-toolbar';
            
            // Add language indicator
            const languageIndicator = document.createElement('span');
            languageIndicator.className = 'language-indicator';
            languageIndicator.textContent = 'Python';
            editorToolbar.appendChild(languageIndicator);
            
            // Add auto-save toggle
            const autoSaveLabel = document.createElement('label');
            autoSaveLabel.className = 'auto-save-label';
            autoSaveLabel.innerHTML = 'Auto-save: ';
            
            const autoSaveToggle = document.createElement('input');
            autoSaveToggle.type = 'checkbox';
            autoSaveToggle.className = 'auto-save-toggle';
            autoSaveToggle.id = `auto-save-${task.id}`;
            
            autoSaveLabel.appendChild(autoSaveToggle);
            editorToolbar.appendChild(autoSaveLabel);
            
            // Add save button
            const saveButton = document.createElement('button');
            saveButton.className = 'save-code-btn';
            saveButton.textContent = 'Save Changes';
            saveButton.disabled = true; // Initially disabled until changes are made
            editorToolbar.appendChild(saveButton);
            
            // Add status indicator
            const statusIndicator = document.createElement('span');
            statusIndicator.className = 'save-status';
            statusIndicator.textContent = 'No changes';
            editorToolbar.appendChild(statusIndicator);
            
            snippetCode.appendChild(editorToolbar);
            
            // Create the code editor
            const editorWrapper = document.createElement('div');
            editorWrapper.className = 'editor-wrapper';
            
            const codeTextarea = document.createElement('textarea');
            codeTextarea.className = 'code-textarea';
            codeTextarea.value = task.output_content;
            codeTextarea.spellcheck = false;
            codeTextarea.setAttribute('data-task-id', task.id);
            codeTextarea.setAttribute('data-agent', 'Backend_Developer');
            
            // Add line numbers
            const lineNumbers = document.createElement('div');
            lineNumbers.className = 'line-numbers';
            updateLineNumbers(codeTextarea, lineNumbers);
            
            editorWrapper.appendChild(lineNumbers);
            editorWrapper.appendChild(codeTextarea);
            snippetCode.appendChild(editorWrapper);
            
            // Set up event listeners
            let originalCode = codeTextarea.value;
            let changeTimeout = null;
            
            codeTextarea.addEventListener('input', function() {
                // Update line numbers
                updateLineNumbers(codeTextarea, lineNumbers);
                
                // Enable save button and update status
                saveButton.disabled = false;
                statusIndicator.textContent = 'Unsaved changes';
                statusIndicator.className = 'save-status unsaved';
                
                // Handle auto-save
                if (autoSaveToggle.checked) {
                    clearTimeout(changeTimeout);
                    changeTimeout = setTimeout(() => {
                        const updatedCode = codeTextarea.value;
                        saveCodeChanges(task.id, updatedCode, statusIndicator, saveButton);
                    }, 2000); // Auto-save after 2 seconds of inactivity
                }
            });
            
            codeTextarea.addEventListener('scroll', function() {
                lineNumbers.scrollTop = codeTextarea.scrollTop;
            });
            
            // Handle tab key for indentation
            codeTextarea.addEventListener('keydown', function(e) {
                if (e.key === 'Tab') {
                    e.preventDefault();
                    const start = this.selectionStart;
                    const end = this.selectionEnd;
                    
                    // Insert tab at cursor position
                    this.value = this.value.substring(0, start) + '    ' + this.value.substring(end);
                    
                    // Move cursor after the inserted tab
                    this.selectionStart = this.selectionEnd = start + 4;
                    
                    // Trigger input event to update line numbers and status
                    this.dispatchEvent(new Event('input'));
                }
            });
            
            // Save button click handler
            saveButton.onclick = function() {
                const updatedCode = codeTextarea.value;
                saveCodeChanges(task.id, updatedCode, statusIndicator, saveButton);
            };
            snippetContainer.appendChild(snippetCode);
            
            codeSnippetsDiv.appendChild(snippetContainer);
        });
    }
    
    // Display frontend code snippets
    if (frontendTasks.length > 0) {
        const frontendHeader = document.createElement('h2');
        frontendHeader.textContent = 'Frontend Code';
        frontendHeader.className = 'code-section-header';
        codeSnippetsDiv.appendChild(frontendHeader);
        
        frontendTasks.forEach(task => {
            const snippetContainer = document.createElement('div');
            snippetContainer.className = 'code-snippet-container';
            
            const snippetHeader = document.createElement('h3');
            snippetHeader.textContent = task.description;
            snippetContainer.appendChild(snippetHeader);
            
            // Create IDE-like code editor
            const snippetCode = document.createElement('div');
            snippetCode.className = 'code-editor-container';
            
            // Create toolbar
            const editorToolbar = document.createElement('div');
            editorToolbar.className = 'editor-toolbar';
            
            // Add language indicator
            const languageIndicator = document.createElement('span');
            languageIndicator.className = 'language-indicator';
            languageIndicator.textContent = 'JavaScript';
            editorToolbar.appendChild(languageIndicator);
            
            // Add auto-save toggle
            const autoSaveLabel = document.createElement('label');
            autoSaveLabel.className = 'auto-save-label';
            autoSaveLabel.innerHTML = 'Auto-save: ';
            
            const autoSaveToggle = document.createElement('input');
            autoSaveToggle.type = 'checkbox';
            autoSaveToggle.className = 'auto-save-toggle';
            autoSaveToggle.id = `auto-save-${task.id}`;
            
            autoSaveLabel.appendChild(autoSaveToggle);
            editorToolbar.appendChild(autoSaveLabel);
            
            // Add save button
            const saveButton = document.createElement('button');
            saveButton.className = 'save-code-btn';
            saveButton.textContent = 'Save Changes';
            saveButton.disabled = true; // Initially disabled until changes are made
            editorToolbar.appendChild(saveButton);
            
            // Add status indicator
            const statusIndicator = document.createElement('span');
            statusIndicator.className = 'save-status';
            statusIndicator.textContent = 'No changes';
            editorToolbar.appendChild(statusIndicator);
            
            snippetCode.appendChild(editorToolbar);
            
            // Create the code editor
            const editorWrapper = document.createElement('div');
            editorWrapper.className = 'editor-wrapper';
            
            const codeTextarea = document.createElement('textarea');
            codeTextarea.className = 'code-textarea';
            codeTextarea.value = task.output_content;
            codeTextarea.spellcheck = false;
            codeTextarea.setAttribute('data-task-id', task.id);
            codeTextarea.setAttribute('data-agent', 'Frontend_Developer');
            
            // Add line numbers
            const lineNumbers = document.createElement('div');
            lineNumbers.className = 'line-numbers';
            updateLineNumbers(codeTextarea, lineNumbers);
            
            editorWrapper.appendChild(lineNumbers);
            editorWrapper.appendChild(codeTextarea);
            snippetCode.appendChild(editorWrapper);
            
            // Set up event listeners
            let originalCode = codeTextarea.value;
            let changeTimeout = null;
            
            codeTextarea.addEventListener('input', function() {
                // Update line numbers
                updateLineNumbers(codeTextarea, lineNumbers);
                
                // Enable save button and update status
                saveButton.disabled = false;
                statusIndicator.textContent = 'Unsaved changes';
                statusIndicator.className = 'save-status unsaved';
                
                // Handle auto-save
                if (autoSaveToggle.checked) {
                    clearTimeout(changeTimeout);
                    changeTimeout = setTimeout(() => {
                        const updatedCode = codeTextarea.value;
                        saveCodeChanges(task.id, updatedCode, statusIndicator, saveButton);
                    }, 2000); // Auto-save after 2 seconds of inactivity
                }
            });
            
            codeTextarea.addEventListener('scroll', function() {
                lineNumbers.scrollTop = codeTextarea.scrollTop;
            });
            
            // Handle tab key for indentation
            codeTextarea.addEventListener('keydown', function(e) {
                if (e.key === 'Tab') {
                    e.preventDefault();
                    const start = this.selectionStart;
                    const end = this.selectionEnd;
                    
                    // Insert tab at cursor position
                    this.value = this.value.substring(0, start) + '    ' + this.value.substring(end);
                    
                    // Move cursor after the inserted tab
                    this.selectionStart = this.selectionEnd = start + 4;
                    
                    // Trigger input event to update line numbers and status
                    this.dispatchEvent(new Event('input'));
                }
            });
            
            // Save button click handler
            saveButton.onclick = function() {
                const updatedCode = codeTextarea.value;
                saveCodeChanges(task.id, updatedCode, statusIndicator, saveButton);
            };
            snippetContainer.appendChild(snippetCode);
            
            codeSnippetsDiv.appendChild(snippetContainer);
        });
    }
}

/**
 * Update line numbers in the code editor
 */
function updateLineNumbers(textarea, lineNumbersElement) {
    const lines = textarea.value.split('\n');
    const lineCount = lines.length;
    let lineNumbersHTML = '';
    
    for (let i = 1; i <= lineCount; i++) {
        lineNumbersHTML += `<div class="line-number">${i}</div>`;
    }
    
    lineNumbersElement.innerHTML = lineNumbersHTML;
    
    // Adjust height to match textarea
    lineNumbersElement.style.height = textarea.scrollHeight + 'px';
}

/**
 * Save code changes to shared memory
 */
function saveCodeChanges(taskId, updatedCode, statusIndicator, saveButton) {
    // Update UI to show saving in progress
    if (statusIndicator) {
        statusIndicator.textContent = 'Saving...';
        statusIndicator.className = 'save-status saving';
    }
    
    if (saveButton) {
        saveButton.disabled = true;
    }
    
    // Create a loading indicator in the global status
    updateStatus('Saving code changes...');
    
    fetch(`${API_BASE_URL}/api/update_code`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            task_id: taskId,
            updated_code: updatedCode
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            updateStatus('Code changes saved successfully');
            
            if (statusIndicator) {
                statusIndicator.textContent = 'Saved';
                statusIndicator.className = 'save-status saved';
                
                // Reset to "No changes" after a delay
                setTimeout(() => {
                    if (statusIndicator.textContent === 'Saved') {
                        statusIndicator.textContent = 'No changes';
                        statusIndicator.className = 'save-status';
                    }
                }, 3000);
            }
        } else {
            updateStatus(`Error saving code: ${data.error}`, true);
            
            if (statusIndicator) {
                statusIndicator.textContent = 'Error saving';
                statusIndicator.className = 'save-status error';
            }
            
            if (saveButton) {
                saveButton.disabled = false;
            }
        }
    })
    .catch(error => {
        console.error('Error saving code:', error);
        updateStatus('Error connecting to the server', true);
        
        if (statusIndicator) {
            statusIndicator.textContent = 'Error saving';
            statusIndicator.className = 'save-status error';
        }
        
        if (saveButton) {
            saveButton.disabled = false;
        }
    });
}

/**
 * Display design specs from UI/UX Designer tasks
 */
function displayDesignSpecs(tasks) {
    designSpecsDiv.innerHTML = '';
    
    // Log tasks for debugging
    console.log('Looking for UI/UX Designer tasks:', tasks);
    
    // First try to find tasks with the exact agent name
    let uiuxTasks = tasks.filter(task => 
        task.agent === 'UI_UX_Designer' && 
        task.status === 'completed' && 
        task.output_content
    );
    
    // If no tasks found, try with a more flexible search
    if (uiuxTasks.length === 0) {
        uiuxTasks = tasks.filter(task => 
            task.agent && 
            (task.agent.includes('UI') || task.agent.includes('UX') || task.agent.includes('Design')) && 
            task.status === 'completed' && 
            task.output_content
        );
    }
    
    console.log('Found UI/UX Designer tasks:', uiuxTasks);
    
    if (uiuxTasks.length === 0) {
        designSpecsDiv.textContent = 'No design specifications available. Please check the server logs.';
        return;
    }
    
    const designHeader = document.createElement('h2');
    designHeader.textContent = 'UI/UX Design Specifications';
    designHeader.className = 'code-section-header';
    designSpecsDiv.appendChild(designHeader);
    
    uiuxTasks.forEach(task => {
        const specContainer = document.createElement('div');
        specContainer.className = 'design-spec-container';
        
        const specHeader = document.createElement('h3');
        specHeader.textContent = task.description;
        specContainer.appendChild(specHeader);
        
        const specContent = document.createElement('div');
        specContent.className = 'design-spec-content';
        
        // Convert markdown to HTML if the content looks like markdown
        if (task.output_content.includes('#') || task.output_content.includes('*')) {
            // Simple markdown conversion for headers and lists
            let htmlContent = task.output_content
                .replace(/^### (.*$)/gm, '<h3>$1</h3>')
                .replace(/^## (.*$)/gm, '<h2>$1</h2>')
                .replace(/^# (.*$)/gm, '<h1>$1</h1>')
                .replace(/\*\*(.*)\*\*/gm, '<strong>$1</strong>')
                .replace(/\*(.*)\*/gm, '<em>$1</em>')
                .replace(/- (.*)/gm, '<li>$1</li>')
                .replace(/<\/li>\n<li>/g, '</li><li>');
            
            // Wrap lists in ul tags
            if (htmlContent.includes('<li>')) {
                htmlContent = htmlContent.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
            }
            
            specContent.innerHTML = htmlContent;
        } else {
            specContent.textContent = task.output_content;
        }
        
        specContainer.appendChild(specContent);
        designSpecsDiv.appendChild(specContainer);
    });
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
 * Open the VSCode editor in a new tab
 */
async function openVSCodeEditor() {
    try {
        updateStatus('Getting VSCode URL...');
        
        const response = await fetch(`${API_BASE_URL}/api/vscode/url`);
        const data = await response.json();
        
        if (data.success) {
            // Open VSCode in a new tab
            window.open(data.data.url, '_blank');
            updateStatus('VSCode editor opened in a new tab.');
        } else {
            updateStatus(`Error: ${data.error}`, true);
            
            // If VSCode is not enabled, show a message
            if (data.error.includes('not enabled')) {
                alert('VSCode integration is not enabled. Please enable it in the .env file by setting USE_VSCODE=true and restart the server.');
            }
        }
    } catch (error) {
        console.error('API error:', error);
        updateStatus('Error connecting to the server. Please try again.', true);
    }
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

// --- LLM Config Settings Modal Logic ---
const openSettingsBtn = document.getElementById('open-settings-btn');
const settingsModal = document.getElementById('settings-modal');
const closeSettingsBtn = document.getElementById('close-settings-btn');
const llmConfigForm = document.getElementById('llm-config-form');
const llmConfigTableBody = document.getElementById('llm-config-table-body');

function openSettingsModal() {
    settingsModal.classList.remove('hidden');
    fetchLLMConfig();
}
function closeSettingsModal() {
    settingsModal.classList.add('hidden');
}
openSettingsBtn.addEventListener('click', openSettingsModal);
closeSettingsBtn.addEventListener('click', closeSettingsModal);
window.addEventListener('click', (e) => {
    if (e.target === settingsModal) closeSettingsModal();
});

function fetchLLMConfig() {
    fetch(`${API_BASE_URL}/api/llm-config`)
        .then(res => res.json())
        .then(data => {
            if (data.success && data.config) {
                renderLLMConfigTable(data.config);
            }
        });
}
function renderLLMConfigTable(config) {
    llmConfigTableBody.innerHTML = '';
    Object.entries(config).forEach(([agent, {provider, model}]) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${agent}</td>
            <td><input type="text" name="provider-${agent}" value="${provider}" /></td>
            <td><input type="text" name="model-${agent}" value="${model}" /></td>
        `;
        llmConfigTableBody.appendChild(row);
    });
}
llmConfigForm.addEventListener('submit', function(e) {
    e.preventDefault();
    const rows = llmConfigTableBody.querySelectorAll('tr');
    const newConfig = {};
    rows.forEach(row => {
        const agent = row.children[0].textContent;
        const provider = row.children[1].querySelector('input').value.trim();
        const model = row.children[2].querySelector('input').value.trim();
        newConfig[agent] = {provider, model};
    });
    fetch(`${API_BASE_URL}/api/llm-config`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({config: newConfig})
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            closeSettingsModal();
            statusMessageDiv.textContent = 'LLM config updated!';
        } else {
            alert('Failed to update config: ' + (data.error || 'Unknown error'));
        }
    });
});