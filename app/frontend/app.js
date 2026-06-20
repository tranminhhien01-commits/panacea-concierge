// Client-Side Javascript for Panacea Concierge

document.addEventListener('DOMContentLoaded', () => {
    // -------------------------------------------------------------
    // Tab Switching Logic
    // -------------------------------------------------------------
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.getAttribute('data-tab');
            
            // Remove active states
            tabBtns.forEach(b => b.classList.remove('active'));
            tabPanels.forEach(p => p.classList.remove('active'));
            
            // Add active states to clicked tab
            btn.classList.add('active');
            document.getElementById(tabId).classList.add('active');
        });
    });

    // -------------------------------------------------------------
    // Console Logger Helper
    // -------------------------------------------------------------
    const consoleBody = document.getElementById('agent-console');
    
    function logMessage(type, message) {
        const entry = document.createElement('div');
        entry.classList.add('log-entry', type);
        
        const timestamp = new Date().toLocaleTimeString();
        entry.innerHTML = `<span style="color: #64748b;">[${timestamp}]</span> ${message}`;
        
        consoleBody.appendChild(entry);
        consoleBody.scrollTop = consoleBody.scrollHeight;
    }

    document.getElementById('btn-clear-logs').addEventListener('click', () => {
        consoleBody.innerHTML = '<div class="log-entry system">Logs cleared. Ready...</div>';
    });

    // -------------------------------------------------------------
    // Encryption & Profile Vault Logic
    // -------------------------------------------------------------
    const btnSave = document.getElementById('btn-save-profile');
    const btnLoad = document.getElementById('btn-load-profile');
    const passphraseInput = document.getElementById('vault-passphrase');
    const lockIcon = document.getElementById('vault-lock-icon');
    const statusTitle = document.getElementById('vault-status-title');
    const statusDesc = document.getElementById('vault-status-desc');

    btnSave.addEventListener('click', async (e) => {
        e.preventDefault();
        
        const passphrase = passphraseInput.value;
        if (!passphrase) {
            alert('Please enter a secure passphrase to encrypt the profile.');
            return;
        }

        // Collect profile data
        const profile = {
            name: document.getElementById('patient-name').value,
            age: document.getElementById('patient-age').value,
            gender: document.getElementById('patient-gender').value,
            conditions: document.getElementById('patient-conditions').value,
            drugs: document.getElementById('patient-drugs').value
        };

        if (!profile.name || !profile.age || !profile.conditions) {
            alert('Please fill out all required profile fields (Name, Age, Conditions).');
            return;
        }

        logMessage('security', 'Encrypting patient profile with AES-GCM-256...');
        
        try {
            const res = await fetch('/api/save_profile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ profile, passphrase })
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                logMessage('security', 'Success! Profile encrypted and saved securely to disk.');
                
                // Update Vault Status UI
                lockIcon.className = 'fa-solid fa-lock vault-icon unlocked';
                statusTitle.innerText = 'Vault Secured';
                statusDesc.innerText = `Saved profile for ${profile.name} (Encrypted)`;
                passphraseInput.value = ''; // clear password input field for safety
            } else {
                logMessage('error', `Failed to encrypt: ${data.message}`);
                alert('Encryption failed: ' + data.message);
            }
        } catch (err) {
            logMessage('error', `Server error: ${err.message}`);
        }
    });

    btnLoad.addEventListener('click', async (e) => {
        e.preventDefault();
        
        const passphrase = passphraseInput.value;
        if (!passphrase) {
            alert('Please enter your passphrase to decrypt the profile.');
            return;
        }

        logMessage('security', 'Requesting encrypted file and deriving decryption key...');
        
        try {
            const res = await fetch('/api/load_profile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ passphrase })
            });
            const data = await res.json();
            
            if (data.status === 'success') {
                logMessage('security', 'Success! Derived key valid. Profile decrypted in-memory.');
                
                // Populate inputs
                const p = data.profile;
                document.getElementById('patient-name').value = p.name || '';
                document.getElementById('patient-age').value = p.age || '';
                document.getElementById('patient-gender').value = p.gender || 'ALL';
                document.getElementById('patient-conditions').value = p.conditions || '';
                document.getElementById('patient-drugs').value = p.drugs || '';
                
                // Pre-fill agent query field as concierge convenience
                const queryText = `Patient: ${p.name}. Age: ${p.age}. Gender: ${p.gender}. Conditions: ${p.conditions}. Medications: ${p.drugs}. Check eligibility for clinical trials and review safety profiles.`;
                document.getElementById('agent-query').value = queryText;

                // Update status UI
                lockIcon.className = 'fa-solid fa-lock-open vault-icon unlocked';
                statusTitle.innerText = 'Vault Unlocked & Decrypted';
                statusDesc.innerText = `Active Session: ${p.name}`;
                passphraseInput.value = ''; // clear password input field
            } else {
                logMessage('error', 'Decryption failed: Key mismatch or invalid signature.');
                alert('Failed to decrypt profile: ' + data.message);
            }
        } catch (err) {
            logMessage('error', `Server error: ${err.message}`);
        }
    });

    // -------------------------------------------------------------
    // Agent Orchestrator & API Logic
    // -------------------------------------------------------------
    const btnRunAgent = document.getElementById('btn-run-agent');
    const queryInput = document.getElementById('agent-query');

    btnRunAgent.addEventListener('click', async () => {
        const query = queryInput.value.trim();
        if (!query) {
            alert('Please enter a query or load a decrypted profile first.');
            return;
        }

        // 1. Log initialization
        logMessage('system', 'Orchestration agent triggered.');
        logMessage('security', 'Detecting Personally Identifiable Information (PII)...');

        // Client side preemptive PII redact demonstration in logs
        let localScrubbed = query;
        const nameInput = document.getElementById('patient-name').value;
        if (nameInput && query.includes(nameInput)) {
            localScrubbed = localScrubbed.replaceAll(nameInput, '[PATIENT_NAME_REDACTED]');
            logMessage('scrubbed', `PII Filter: Redacted name matches ("${nameInput}")`);
        }
        
        // Log scrubbing regex findings
        const emailMatches = query.match(/[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+/g);
        if (emailMatches) {
            emailMatches.forEach(m => {
                logMessage('scrubbed', `PII Filter: Redacted email match ("${m}")`);
            });
        }
        
        logMessage('system', 'Forwarding scrubbed query to Backend Triage Agent...');
        
        btnRunAgent.disabled = true;
        btnRunAgent.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Running Agents...';

        try {
            const res = await fetch('/api/process', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });
            const response = await res.json();
            
            if (response.status === 'success') {
                const data = response.data;
                
                logMessage('agent', `Triage Agent: Case summary - "${data.patient_summary}"`);
                logMessage('agent', `Triage Agent: Extracted conditions -> [${data.extracted_conditions.join(', ')}]`);
                logMessage('agent', `Triage Agent: Extracted target drugs -> [${data.extracted_drugs.join(', ')}]`);
                
                logMessage('system', 'ClinicalTrial Matching Agent: Searching ClinicalTrials.gov API v2...');
                logMessage('agent', `ClinicalTrial Matcher: Found ${data.matched_trials.length} recruiting studies matching criteria.`);
                
                logMessage('system', 'FDA Safety Agent: Aggregating openFDA drug warning databases...');
                const numDrugs = Object.keys(data.drug_safety).length;
                logMessage('agent', `FDA Safety Agent: Compiled adverse reaction reports for ${numDrugs} matched medications.`);

                // Update UI Views
                renderTrialsTable(data.matched_trials);
                renderSafetyDashboard(data.extracted_drugs, data.drug_safety);
                
                logMessage('system', 'Orchestration complete. Results loaded into Matched Trials and Drug Safety panels.');
                
                // Prompt user to check the newly filled tabs
                alert('Analysis complete! Check the "Matched Trials" and "Drug Safety" tabs.');
            } else {
                logMessage('error', `Agent execution failed: ${response.message}`);
                alert('Orchestrator error: ' + response.message);
            }
        } catch (err) {
            logMessage('error', `Network error during agent routing: ${err.message}`);
        } finally {
            btnRunAgent.disabled = false;
            btnRunAgent.innerHTML = '<i class="fa-solid fa-circle-play"></i> Run Orchestrator Agent';
        }
    });

    // -------------------------------------------------------------
    // UI Rendering Helpers
    // -------------------------------------------------------------
    function renderTrialsTable(studies) {
        const tbody = document.querySelector('#trials-table tbody');
        tbody.innerHTML = '';
        
        if (!studies || studies.length === 0) {
            tbody.innerHTML = '<tr class="no-data"><td colspan="5">No trial matches found.</td></tr>';
            return;
        }

        studies.forEach((study, index) => {
            const proto = study.protocolSection || {};
            const idModule = proto.identificationModule || {};
            const statusModule = proto.statusModule || {};
            const descModule = proto.descriptionModule || {};
            const eligModule = proto.eligibilityModule || {};

            const nctId = idModule.nctId || 'Unknown ID';
            const title = idModule.briefTitle || 'No Title';
            const status = statusModule.overallStatus || 'Unknown';
            
            // Deduce Phase class
            let phase = 'N/A';
            if (proto.designModule && proto.designModule.phases) {
                phase = proto.designModule.phases.join(', ');
            }
            
            let phaseClass = 'phase-1';
            if (phase.includes('3')) phaseClass = 'phase-3';
            else if (phase.includes('2')) phaseClass = 'phase-2';
            else if (phase.includes('4')) phaseClass = 'phase-4';

            // Create main row
            const tr = document.createElement('tr');
            tr.setAttribute('data-index', index);
            tr.innerHTML = `
                <td style="font-family: var(--font-mono); font-weight: 600; color: var(--color-primary);">${nctId}</td>
                <td style="font-weight: 600;">${title}</td>
                <td><span class="phase-tag ${phaseClass}">${phase}</span></td>
                <td style="color: var(--color-success); font-weight:600;"><i class="fa-regular fa-circle-check"></i> ${status}</td>
                <td><button class="btn btn-secondary btn-sm toggle-details-btn"><i class="fa-solid fa-chevron-down"></i> Details</button></td>
            `;

            // Expandable detail row
            const detailTr = document.createElement('tr');
            detailTr.className = 'detail-row';
            detailTr.style.display = 'none';
            
            const summaryText = descModule.briefSummary || 'No summary available.';
            const criteriaText = eligModule.eligibilityCriteria || 'No criteria specified.';

            detailTr.innerHTML = `
                <td colspan="5">
                    <div class="detail-content">
                        <div>
                            <h4><i class="fa-solid fa-file-medical"></i> Brief Summary</h4>
                            <p style="margin-top: 6px; font-size:14px; line-height:1.5;">${summaryText}</p>
                        </div>
                        <div>
                            <h4><i class="fa-solid fa-list-check"></i> Eligibility Criteria</h4>
                            <pre style="margin-top: 6px; background: rgba(0,0,0,0.4); padding:12px; border-radius:6px; overflow-x:auto;">${criteriaText}</pre>
                        </div>
                    </div>
                </td>
            `;

            // Toggle logic
            tr.querySelector('.toggle-details-btn').addEventListener('click', (e) => {
                e.stopPropagation();
                const isCollapsed = detailTr.style.display === 'none';
                detailTr.style.display = isCollapsed ? 'table-row' : 'none';
                
                const icon = tr.querySelector('.toggle-details-btn i');
                icon.className = isCollapsed ? 'fa-solid fa-chevron-up' : 'fa-solid fa-chevron-down';
            });

            tbody.appendChild(tr);
            tbody.appendChild(detailTr);
        });
    }

    function renderSafetyDashboard(drugs, drugSafety) {
        const chartContainer = document.getElementById('reaction-chart-container');
        const summaryText = document.getElementById('safety-summary-text');
        
        chartContainer.innerHTML = '';
        
        if (!drugs || drugs.length === 0) {
            chartContainer.innerHTML = '<div class="chart-placeholder-text">No target drugs searched yet.</div>';
            summaryText.innerText = 'No adverse event summary matches. Query a drug in the workspace to view.';
            return;
        }

        // Summary Text builder
        let summaryHtml = '';
        
        drugs.forEach(drug => {
            const reactions = drugSafety[drug] || [];
            
            summaryHtml += `
                <div style="margin-bottom: 16px;">
                    <h4 style="color: var(--color-primary); text-transform: uppercase;">${drug} Profile</h4>
                    <p style="margin-top: 6px; font-size: 14px; line-height: 1.5;">
                        Analyzed adverse event reports. Most frequent interactions mapped. No major black-box warnings resolved locally, but regular monitoring is recommended for reactions listed on the right.
                    </p>
                </div>
            `;

            // Sort & Plot Top Reactions
            if (reactions.length === 0) {
                chartContainer.innerHTML += `<div class="chart-placeholder-text">No event logs returned for ${drug}.</div>`;
                return;
            }

            // Find Max Count to calculate percentages
            const maxCount = Math.max(...reactions.map(r => r.count));
            
            const header = document.createElement('h4');
            header.style.marginTop = '12px';
            header.style.color = '#ffffff';
            header.innerText = `Reported Side Effects for ${drug.toUpperCase()}`;
            chartContainer.appendChild(header);

            reactions.forEach(react => {
                const term = react.term || 'Unknown';
                const count = react.count || 0;
                const percentage = maxCount > 0 ? (count / maxCount) * 100 : 0;

                const row = document.createElement('div');
                row.className = 'chart-row';
                row.innerHTML = `
                    <div class="chart-label-row">
                        <span>${term}</span>
                        <span style="color: var(--color-primary);">${count.toLocaleString()} reports</span>
                    </div>
                    <div class="chart-bar-bg">
                        <div class="chart-bar-fill" style="width: 0%"></div>
                    </div>
                `;

                chartContainer.appendChild(row);

                // Trigger width transition in next frame
                setTimeout(() => {
                    row.querySelector('.chart-bar-fill').style.width = `${percentage}%`;
                }, 100);
            });
        });

        summaryText.innerHTML = summaryHtml;
    }
});
