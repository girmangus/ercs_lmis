frappe.ready(() => {
    frappe.call({
        method: 'ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.dashboard.get_region_summary',
        callback: function(r) {
            const regions = r.message || [];

            if (!regions.length) return;

            const cards = regions.map(region => {
                return {
                    name: region.region_name,
                    label: region.region_name,
                    value: `${region.total_properties} Props / ${region.total_rooms} Rooms`,
                    type: 'custom',
                    custom: 1
                };
            });

            // Append to the workspace card area
            const container = $('[data-workspace-name="Your Workspace Name"] .card-custom');
            if (container.length) {
                cards.forEach(card => {
                    container.append(`
                        <div class="custom-card-box">
                            <div class="custom-card-content">
                                <h5>${card.label}</h5>
                                <p>${card.value}</p>
                            </div>
                        </div>
                    `);
                });
            }
        }
    });
});
