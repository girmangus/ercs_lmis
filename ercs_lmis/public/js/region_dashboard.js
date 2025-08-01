frappe.pages['region-dashboard'].on_page_load = function(wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Region Wise Property Dashboard',
        single_column: true
    });

    let region_filter = null;
    let zone_filter = null;

    frappe.call({
        method: 'ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.get_user_default_zone_region',
        callback: function(r) {
            const user_context = r.message;

            // Only add filters for HQ or Regional
            if (user_context.assignment_type === 'HQ' || user_context.assignment_type === 'Regional') {
                add_filters(wrapper, user_context);
            }

            // Load default data (for all or by user's region/zone)
            load_dashboard(user_context.region, user_context.zone);
        }
    });

    function add_filters(wrapper, user_context) {
        const filter_row = $(`
            <div class="row" style="margin-bottom: 15px;">
                <div class="col-md-3">
                    <label>Region</label>
                    <select class="form-control" id="region-select"></select>
                </div>
                <div class="col-md-3">
                    <label>Zone</label>
                    <select class="form-control" id="zone-select"></select>
                </div>
                <div class="col-md-2">
                    <label>Property Type</label>
                    <select class="form-control" id="property-type-select">
                        <option value="">All</option>
                    </select>
                </div>
                <div class="col-md-2">
                    <label>Leased Status</label>
                    <select class="form-control" id="leased-status-select">
                        <option value="">All</option>
                        <option value="leased">Leased Only</option>
                        <option value="available">Available Only</option>
                    </select>
                </div>
                <div class="col-md-2">
                    <label>&nbsp;</label>
                    <button class="btn btn-primary btn-block" id="apply-filter">Apply</button>
                </div>
            </div>
        `);
       


        $(wrapper).find('.layout-main-section').prepend(filter_row);

        // Load Property Types
        frappe.call({
            method: 'ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.dashboard.get_building_types',
            callback: function (r) {
                const types = r.message || [];
                types.forEach(type => {
                    $('#property-type-select').append(`<option value="${type}">${type}</option>`);
                });
            }
        });


        // Fetch regions
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Regions',
                fields: ['name','region']
            },
            callback: function(res) {
                const regions = res.message || [];
                $('#region-select').append(`<option value="">Select Region</option>`);
                regions.forEach(r => {
                    $('#region-select').append(`<option value="${r.name}">${r.region}</option>`);
                });

                if (user_context.assignment_type === 'Regional') {
                    $('#region-select').val(user_context.region).attr('disabled', true);
                }
            }
        });


        // Load zones when region changes
        $('#region-select').on('change', function() {
            const selected_region = $(this).val();
            $('#zone-select').html(`<option value="">Select Zone</option>`);
            if (!selected_region) return;

            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Zones',
                    filters: { region: selected_region },
                    fields: ['name','zone']
                },
                callback: function(res) {
                    const zones = res.message || [];
                    zones.forEach(z => {
                        $('#zone-select').append(`<option value="${z.name}">${z.zone}</option>`);
                    });
                }
            });
        });



        $('#apply-filter').on('click', function() {
            const region = $('#region-select').val();
            const zone = $('#zone-select').val();
            const building_type = $('#property-type-select').val();
            const leased_status = $('#leased-status-select').val();
            load_dashboard(region, zone, building_type, leased_status);
        });

    }
    function load_dashboard(region = null, zone = null, building_type = null, leased_status = null) {
        frappe.call({
            method: 'ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.dashboard.get_region_property_summary',
            args: { 
                region: region,
                zone: zone,
                building_type: building_type,
                leased_status: leased_status
            },
            callback: function(r) {
                const data = r.message || [];
                if (!data.length) {
                    $('.layout-main-section').append("<p>No data available</p>");
                    return;
                }

                const d = data[0]; // Only one row for selected region/zone
                const body = `
                    <div class="row" style="margin-bottom: 20px;">
                        ${make_kpi("Total Properties", d.total_properties, "#5e64ff")}
                        ${make_kpi("Total Rooms", d.total_rooms, "#36d399")}
                        ${make_kpi("Leased Rooms", d.leased_rooms, "#ffa00a")}
                        ${make_kpi("Available Rooms", d.available_rooms, "#ff5858")}
                    </div>
                    <div class="chart-container" style="height: 300px;"></div>
                `;

                $(wrapper).find('.layout-main-section .dashboard-content').remove();
                $(wrapper).find('.layout-main-section').append(`<div class="dashboard-content">${body}</div>`);

                new frappe.Chart(".chart-container", {
                    title: "Leased vs Available Rooms",
                    data: {
                        labels: [d.region + (d.zone ? " - " + d.zone : "")],
                        datasets: [
                            {
                                name: "Leased",
                                values: [d.leased_rooms]
                            },
                            {
                                name: "Available",
                                values: [d.available_rooms]
                            }
                        ]
                    },
                    type: 'bar',
                    height: 300,
                    colors: ['#ffa00a', '#ff5858']
                });
            }
        });
    }

    function make_kpi(title, value, color) {
        return `
            <div class="col-md-3">
                <div class="card" style="border-left: 5px solid ${color}; box-shadow: 0 2px 6px rgba(0,0,0,0.1); padding: 10px;">
                    <h5 style="margin: 0; font-size: 16px; color: ${color};">${title}</h5>
                    <h2 style="margin: 5px 0 0 0; font-weight: bold;">${value}</h2>
                </div>
            </div>
        `;
    }
};
