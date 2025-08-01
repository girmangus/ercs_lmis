frappe.pages['region-drilldown'].on_page_load = function(wrapper) {
    $(wrapper).html(`
        <div id="drilldown-path" style="font-size: 14px; margin-bottom: 10px;"></div>
        <div id="drilldown-container" class="p-4"></div>
    `);

    let current_context = {
        region: null,
        region_label: null,
        zone: null,
        zone_label: null,
        property: null,
        property_label: null,
        room: null
    };

    function update_path(parts) {
        const html = parts.map((p, i) => {
            if (i < parts.length - 1) {
                return `<span style="color: #007bff; cursor: pointer;" class="breadcrumb-link" data-level="${i}">${p}</span> &gt; `;
            } else {
                return `<strong>${p}</strong>`;
            }
        }).join("");
        $('#drilldown-path').html(html);
    }

    $(document).on('click', '.breadcrumb-link', function() {
        const level = $(this).data('level');
        if (level === 0) {
            load_regions();
        } else if (level === 1 && current_context.region) {
            load_zones(current_context.region, current_context.region_label);
        } else if (level === 2 && current_context.zone) {
            load_properties(current_context.zone, current_context.zone_label);
        } else if (level === 3 && current_context.property) {
            load_rooms(current_context.property, current_context.property_label);
        }
    });

    function load_regions() {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Regions',
                fields: ['name', 'region']
            },
            callback: function(r) {
                const data = r.message || [];
                update_path(["Home"]);
                current_context = {};
                render_list("Regions", data, region => {
                    current_context.region = region.name;
                    current_context.region_label = region.region;
                    load_zones(region.name, region.region);
                });
            }
        });
    }

    function load_zones(region_name, region_label) {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Zones',
                filters: { region: region_name },
                fields: ['name', 'zone']
            },
            callback: function(r) {
                const data = r.message || [];
                update_path(["Home", region_label]);
                render_list("Zones", data, zone => {
                    current_context.zone = zone.name;
                    current_context.zone_label = zone.zone;
                    load_properties(zone.name, zone.zone);
                });
            }
        });
    }

    function load_properties(zone_name, zone_label) {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Properties',
                filters: { zone: zone_name },
                fields: ['name', 'property_name', 'building_type', 'total_rooms']
            },
            callback: function(r) {
                const data = r.message || [];
                update_path(["Home", current_context.region_label, zone_label]);
                render_list("Properties", data, property => {
                    current_context.property = property.name;
                    current_context.property_label = property.property_name;
                    load_rooms(property.name, property.property_name);
                });
            }
        });
    }

    function load_rooms(property_name, property_label) {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Rooms',
                filters: { property: property_name },
                fields: ['name', 'room_code', 'size', 'status']
            },
            callback: function(r) {
                const data = r.message || [];
                update_path(["Home", current_context.region_label, current_context.zone_label, property_label]);
                render_list("Rooms", data, room => {
                    current_context.room = room.name;
                    load_lease(room.name);
                });
            }
        });
    }

    function load_lease(room_name) {
        frappe.call({
            method: 'frappe.client.get_list',
            args: {
                doctype: 'Lease Agreement',
                filters: { room: room_name },
                fields: ['name', 'tenant', 'lease_start_date', 'lease_end_date']
            },
            callback: function(r) {
                const data = r.message || [];
                update_path(["Home", current_context.region_label, current_context.zone_label, current_context.property_label, room_name]);
                render_list("Lease Agreements", data);
            }
        });
    }

    function render_list(title, items, on_click) {
        const container = $('#drilldown-container');
        container.empty();
        container.append(`<h4>${title}</h4>`);
        items.forEach(item => {
            container.append(`
                <div class="card p-2 mb-2" style="cursor: pointer;">
                    ${Object.values(item).join(" | ")}
                </div>
            `);
        });
        if (on_click) {
            container.find('.card').each((i, el) => {
                $(el).on('click', () => on_click(items[i]));
            });
        }
    }

    load_regions();
};
