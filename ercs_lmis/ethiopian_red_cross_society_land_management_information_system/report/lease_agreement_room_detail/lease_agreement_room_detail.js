// Copyright (c) 2025, Rackmint System PLC
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Lease Agreement Room Detail"] = {
    filters: [
        {
            fieldname: "region",
            label: "Region",
            fieldtype: "Link",
            options: "Regions"
        },
        {
            fieldname: "zone",
            label: "Zone",
            fieldtype: "Link",
            options: "Zones",
            get_query: function () {
                const region = frappe.query_report.get_filter_value('region');
                return {
                    filters: region ? { region: region } : {}
                };
            }
        },
        {
            fieldname: "tenant",
            label: "Tenant",
            fieldtype: "Link",
            options: "Tenants",
            get_query: function () {
                const region = frappe.query_report.get_filter_value('region');
                const zone = frappe.query_report.get_filter_value('zone');
                const filters = {};
                if (region) filters.region = region;
                if (zone) filters.zone = zone;
                return { filters };
            }
        },
        {
            fieldname: "property",
            label: "Property",
            fieldtype: "Link",
            options: "Properties",
            get_query: function () {
                const region = frappe.query_report.get_filter_value('region');
                const zone = frappe.query_report.get_filter_value('zone');
                const filters = {};
                if (region) filters.region = region;
                if (zone) filters.zone = zone;
                return { filters };
            }
        },
        {
            fieldname: "room",
            label: "Room",
            fieldtype: "Link",
            options: "Rooms",
            get_query: function () {
                const property = frappe.query_report.get_filter_value('property');
                return {
                    filters: property ? { property: property } : {}
                };
            }
        },
        {
            fieldname: "start_date",
            label: "Start Date",
            fieldtype: "Date",
            default: frappe.datetime.get_today().slice(0, 4) + "-07-01"
        },
        {
            fieldname: "end_date",
            label: "End Date",
            fieldtype: "Date",
            default: frappe.datetime.get_today()
        }
    ],

    onload: function (report) {
        frappe.call({
            method: "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.get_user_default_zone_region",
            callback: function (response) {
                const { region, zone, assignment_type } = response.message;

                // For Zonal users
                if (assignment_type === "Zonal") {
                    report.set_filter_value("region", region);
                    report.set_filter_value("zone", zone);

                    report.toggle_filter_editable("region", false);
                    report.toggle_filter_editable("zone", false);

                    frappe.query_report.page.fields_dict.region.df.hidden = 1;
                    frappe.query_report.page.fields_dict.region.refresh();
                }

                // For Regional users
                else if (assignment_type === "Regional") {
                    report.set_filter_value("region", region);
                    report.toggle_filter_editable("region", false);
                }

                // For HQ users, filters remain fully editable
            }
        });

        // When Region changes, clear Zone to trigger refiltering
        report.page.fields_dict.region.$wrapper.on('change', function () {
            report.set_filter_value("zone", null);
        });
    }
};
