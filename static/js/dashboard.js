// ==========================================================
// CloudOps Hub - Dashboard JavaScript
// ==========================================================


// ==========================================================
// API HELPER
// ==========================================================

async function fetchJSON(url, options = {}) {
    const response = await fetch(url, options);

    let data = {};

    try {
        data = await response.json();
    } catch (error) {
        console.error("Invalid JSON response:", error);
    }

    if (!response.ok) {
        throw new Error(data.error || `HTTP ${response.status}`);
    }

    return data;
}


// ==========================================================
// HELPERS
// ==========================================================

function normalizeList(data) {
    if (Array.isArray(data)) {
        return data;
    }

    if (data && Array.isArray(data.data)) {
        return data.data;
    }

    if (data && Array.isArray(data.items)) {
        return data.items;
    }

    return [];
}


function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}


function escapeHTML(value) {
    if (value === null || value === undefined) {
        return "";
    }

    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}


function getValue(object, ...keys) {
    for (const key of keys) {
        if (
            object &&
            object[key] !== undefined &&
            object[key] !== null
        ) {
            return object[key];
        }
    }

    return "";
}


function formatDate(value) {
    if (!value) {
        return "-";
    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return value;
    }

    return date.toLocaleString();
}


// ==========================================================
// PLATFORM HEALTH
// ==========================================================

async function loadPlatformHealth() {
    try {
        const data = await fetchJSON("/api/health");

        setText(
            "platform-status",
            data.status || "healthy"
        );

        setText(
            "api-status",
            "Connected"
        );

    } catch (error) {
        console.error("Health API error:", error);

        setText(
            "platform-status",
            "degraded"
        );

        setText(
            "api-status",
            "Unavailable"
        );
    }
}


// ==========================================================
// DATABASE HEALTH
// ==========================================================

async function loadDatabaseStatus() {
    try {
        const data = await fetchJSON("/api/database");

        if (data.status === "connected") {
            setText(
                "database-status",
                "Connected"
            );
        } else {
            setText(
                "database-status",
                data.status || "Unknown"
            );
        }

    } catch (error) {
        console.error("Database API error:", error);

        setText(
            "database-status",
            "Unavailable"
        );
    }
}


// ==========================================================
// APPLICATIONS
// ==========================================================

async function loadApplications() {
    try {
        const data = await fetchJSON("/api/applications");

        const applications = normalizeList(data);

        setText(
            "application-count",
            applications.length
        );

        const table =
            document.getElementById("applications-table");

        if (!table) {
            return;
        }

        table.innerHTML = "";

        applications.forEach(application => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    ${escapeHTML(application.application_name)}
                </td>

                <td>
                    ${escapeHTML(application.owner)}
                </td>

                <td>
                    ${escapeHTML(application.environment)}
                </td>

                <td>
                    ${escapeHTML(application.status)}
                </td>

                <td>
                    ${escapeHTML(application.repository_url)}
                </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error(
            "Applications API error:",
            error
        );
    }
}


// ==========================================================
// SERVICES
// ==========================================================

async function loadServices() {
    try {
        const data = await fetchJSON("/api/services");

        const services = normalizeList(data);

        setText(
            "service-count",
            services.length
        );

        const table =
            document.getElementById("services-table");

        if (!table) {
            return;
        }

        table.innerHTML = "";

        services.forEach(service => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    ${escapeHTML(service.service_name)}
                </td>

                <td>
                    ${escapeHTML(service.environment)}
                </td>

                <td>
                    ${escapeHTML(service.status)}
                </td>

                <td>
                    ${escapeHTML(formatDate(service.created_at))}
                </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error(
            "Services API error:",
            error
        );
    }
}


// ==========================================================
// ENVIRONMENTS
// ==========================================================

async function loadEnvironments() {
    try {
        const data = await fetchJSON("/api/environments");

        const environments = normalizeList(data);

        setText(
            "environment-count",
            environments.length
        );

        const table =
            document.getElementById("environments-table");

        if (!table) {
            return;
        }

        table.innerHTML = "";

        environments.forEach(environment => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    ${escapeHTML(environment.environment_name)}
                </td>

                <td>
                    ${escapeHTML(environment.cloud_provider)}
                </td>

                <td>
                    ${escapeHTML(environment.region)}
                </td>

                <td>
                    ${escapeHTML(environment.status)}
                </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error(
            "Environments API error:",
            error
        );
    }
}


// ==========================================================
// DEPLOYMENTS
// ==========================================================

async function loadDeployments() {
    try {
        const data = await fetchJSON("/api/deployments");

        const deployments = normalizeList(data);

        setText(
            "deployment-count",
            deployments.length
        );

        const table =
            document.getElementById("deployments-table");

        if (!table) {
            return;
        }

        table.innerHTML = "";

        deployments.forEach(deployment => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    ${escapeHTML(deployment.application_name)}
                </td>

                <td>
                    ${escapeHTML(deployment.version)}
                </td>

                <td>
                    ${escapeHTML(deployment.environment)}
                </td>

                <td>
                    ${escapeHTML(deployment.status)}
                </td>

                <td>
                    ${escapeHTML(deployment.deployed_by)}
                </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error(
            "Deployments API error:",
            error
        );
    }
}


// ==========================================================
// INCIDENTS
// ==========================================================

async function loadIncidents() {
    try {
        const data = await fetchJSON("/api/incidents");

        const incidents = normalizeList(data);

        const openIncidents =
            incidents.filter(incident => {

                const status =
                    String(
                        incident.status || ""
                    ).toLowerCase();

                return (
                    status !== "closed" &&
                    status !== "resolved"
                );
            });

        setText(
            "incident-count",
            openIncidents.length
        );

        const table =
            document.getElementById("incidents-table");

        if (!table) {
            return;
        }

        table.innerHTML = "";

        incidents.forEach(incident => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>
                    ${escapeHTML(incident.application_name)}
                </td>

                <td>
                    ${escapeHTML(incident.title)}
                </td>

                <td>
                    ${escapeHTML(incident.severity)}
                </td>

                <td>
                    ${escapeHTML(incident.status)}
                </td>

                <td>
                    ${escapeHTML(incident.description)}
                </td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        console.error(
            "Incidents API error:",
            error
        );
    }
}


// ==========================================================
// APPLICATION FORM
// ==========================================================

function configureApplicationForm() {
    const form =
        document.getElementById("application-form");

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            const payload = {
                application_name:
                    document.getElementById(
                        "application-name"
                    ).value.trim(),

                owner:
                    document.getElementById(
                        "application-owner"
                    ).value.trim(),

                environment:
                    document.getElementById(
                        "application-environment"
                    ).value.trim(),

                status:
                    document.getElementById(
                        "application-status"
                    ).value,

                repository_url:
                    document.getElementById(
                        "application-repository"
                    ).value.trim() || null
            };

            try {
                await fetchJSON(
                    "/api/applications",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(payload)
                    }
                );

                form.reset();

                await loadApplications();

            } catch (error) {
                console.error(
                    "Application submission error:",
                    error
                );

                alert(error.message);
            }
        }
    );
}


// ==========================================================
// SERVICE FORM
// ==========================================================

function configureServiceForm() {
    const form =
        document.getElementById("service-form");

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            const payload = {
                service_name:
                    document.getElementById(
                        "service-name"
                    ).value.trim(),

                environment:
                    document.getElementById(
                        "service-environment"
                    ).value.trim(),

                status:
                    document.getElementById(
                        "service-status"
                    ).value
            };

            try {
                await fetchJSON(
                    "/api/services",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(payload)
                    }
                );

                form.reset();

                await loadServices();

            } catch (error) {
                console.error(
                    "Service submission error:",
                    error
                );

                alert(error.message);
            }
        }
    );
}


// ==========================================================
// ENVIRONMENT FORM
// ==========================================================

function configureEnvironmentForm() {
    const form =
        document.getElementById("environment-form");

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            const payload = {
                environment_name:
                    document.getElementById(
                        "environment-name"
                    ).value.trim(),

                cloud_provider:
                    document.getElementById(
                        "cloud-provider"
                    ).value.trim(),

                region:
                    document.getElementById(
                        "environment-region"
                    ).value.trim() || null,

                status:
                    document.getElementById(
                        "environment-status"
                    ).value
            };

            try {
                await fetchJSON(
                    "/api/environments",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(payload)
                    }
                );

                form.reset();

                await loadEnvironments();

            } catch (error) {
                console.error(
                    "Environment submission error:",
                    error
                );

                alert(error.message);
            }
        }
    );
}


// ==========================================================
// DEPLOYMENT FORM
// ==========================================================

function configureDeploymentForm() {
    const form =
        document.getElementById("deployment-form");

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            /*
             * app.py requires application_id.
             * The current HTML field asks for an application.
             * For now this field must contain the numeric
             * application ID stored in PostgreSQL.
             */

            const payload = {
                application_id:
                    document.getElementById(
                        "deployment-application"
                    ).value.trim(),

                version:
                    document.getElementById(
                        "deployment-version"
                    ).value.trim(),

                environment:
                    document.getElementById(
                        "deployment-environment"
                    ).value.trim(),

                status:
                    document.getElementById(
                        "deployment-status"
                    ).value,

                deployed_by:
                    document.getElementById(
                        "deployed-by"
                    ).value.trim()
            };

            try {
                await fetchJSON(
                    "/api/deployments",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(payload)
                    }
                );

                form.reset();

                await loadDeployments();

            } catch (error) {
                console.error(
                    "Deployment submission error:",
                    error
                );

                alert(error.message);
            }
        }
    );
}


// ==========================================================
// INCIDENT FORM
// ==========================================================

function configureIncidentForm() {
    const form =
        document.getElementById("incident-form");

    if (!form) {
        return;
    }

    form.addEventListener(
        "submit",
        async event => {

            event.preventDefault();

            const applicationValue =
                document.getElementById(
                    "incident-application"
                ).value.trim();

            const payload = {
                application_id:
                    applicationValue || null,

                title:
                    document.getElementById(
                        "incident-title"
                    ).value.trim(),

                severity:
                    document.getElementById(
                        "incident-severity"
                    ).value,

                status:
                    document.getElementById(
                        "incident-status"
                    ).value,

                description:
                    document.getElementById(
                        "incident-description"
                    ).value.trim() || null
            };

            try {
                await fetchJSON(
                    "/api/incidents",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify(payload)
                    }
                );

                form.reset();

                await loadIncidents();

            } catch (error) {
                console.error(
                    "Incident submission error:",
                    error
                );

                alert(error.message);
            }
        }
    );
}


// ==========================================================
// DASHBOARD REFRESH
// ==========================================================

async function loadDashboard() {
    await Promise.allSettled([
        loadPlatformHealth(),
        loadDatabaseStatus(),
        loadApplications(),
        loadServices(),
        loadEnvironments(),
        loadDeployments(),
        loadIncidents()
    ]);
}


// ==========================================================
// START APPLICATION
// ==========================================================

document.addEventListener(
    "DOMContentLoaded",
    () => {

        configureApplicationForm();
        configureServiceForm();
        configureEnvironmentForm();
        configureDeploymentForm();
        configureIncidentForm();

        const refreshButton =
            document.getElementById(
                "refresh-button"
            );

        if (refreshButton) {
            refreshButton.addEventListener(
                "click",
                loadDashboard
            );
        }

        loadDashboard();

        setInterval(
            loadDashboard,
            30000
        );
    }
);
