// apps/ercs_lmis/ercs_lmis/public/js/user_context_display.js

$(document).ready(function () {
    let userContextData = null;

    // --- Polling function to wait for DOM element ---
    function waitForElement(selector, timeout = 5000) {
        return new Promise((resolve, reject) => {
            const intervalTime = 100;
            let elapsed = 0;

            const interval = setInterval(() => {
                const element = document.querySelector(selector);
                if (element) {
                    clearInterval(interval);
                    resolve(element);
                }
                elapsed += intervalTime;
                if (elapsed >= timeout) {
                    clearInterval(interval);
                    reject(`Element ${selector} not found within ${timeout}ms`);
                }
            }, intervalTime);
        });
    }

    function fetchAndDisplayUserContext() {
        console.log("fetchAndDisplayUserContext: Function called.");

        if (userContextData) {
            console.log("Using cached data.");
            waitForElement('h3.title-text').then(() => {
                displayUserContext(userContextData);
            }).catch(console.warn);
            return;
        }

        frappe.call({
            method: "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.get_user_default_zone_region_names",
            callback: function (r) {
                if (r.message) {
                    userContextData = r.message;
                    console.log("User Context:", userContextData);

                    waitForElement('h3.title-text').then(() => {
                        displayUserContext(userContextData);
                    }).catch(console.warn);
                } else {
                    console.warn("No user context message returned.");
                }
            },
            error: function (err) {
                console.error("frappe.call error:", err);
            }
        });
    }

    function displayUserContext(defaults) {
        let user_context_text = '';

        if (defaults.assignment_type === 'HQ') {
            user_context_text = 'Role: HQ';
        } else if (defaults.assignment_type === 'Regional' && defaults.region) {
            user_context_text = `Access: ${defaults.region} Region`;
        } else if (defaults.assignment_type === 'Zonal' && defaults.zone && defaults.region) {
            user_context_text = `Access: ${defaults.region} / ${defaults.zone} Zone`;
        } else {
            user_context_text = 'Access: Not Assigned (Debug)';
            console.log("Assignment type missing or incomplete:", defaults);
        }

        const title_h3_element = document.querySelector('h3.title-text');
        let injection_container = null;

        if (title_h3_element) {
            injection_container = title_h3_element.parentNode;
        } else {
            injection_container = document.querySelector('.level-left.title-text') || document.querySelector('.page-head h3');
        }

        if (user_context_text && injection_container) {
            let existing_context_span = injection_container.querySelector('.user-context-global-display');

            if (!existing_context_span) {
                let context_span = document.createElement('span');
                context_span.className = 'text-muted user-context-global-display';
                context_span.style.marginLeft = '10px';
                context_span.style.fontSize = '80%';
                context_span.style.fontWeight = 'normal';
                context_span.style.whiteSpace = 'nowrap';

                let icon = document.createElement('i');
                icon.className = 'fa fa-user-circle mr-1';
                context_span.appendChild(icon);

                context_span.appendChild(document.createTextNode(user_context_text));

                if (title_h3_element && injection_container === title_h3_element.parentNode) {
                    injection_container.insertBefore(context_span, title_h3_element.nextSibling);
                } else {
                    injection_container.appendChild(context_span);
                }
            } else {
                existing_context_span.lastChild.nodeValue = user_context_text;
            }
        } else {
            console.log("Could not inject user context span:", user_context_text, injection_container);
        }
    }

    fetchAndDisplayUserContext();

    // On route change, remove and re-fetch
    frappe.router.on('change', function () {
        let existing_global_span = document.querySelector('.user-context-global-display');
        if (existing_global_span) {
            existing_global_span.remove();
        }
        setTimeout(fetchAndDisplayUserContext, 1000);
    });
});
