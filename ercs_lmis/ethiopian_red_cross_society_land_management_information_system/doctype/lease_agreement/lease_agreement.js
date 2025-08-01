// Copyright (c) 2025, Rackmint System PLC and contributors
// For license information, please see license.txt

frappe.ui.form.on('Lease Agreement', {
    refresh: function(frm) {
        frm.trigger('calculate_all_rooms_total');
    },
    calculate_all_rooms_total: function(frm) {
        let total_payment = 0;
        let room_names = (frm.doc.leased_rooms || []).map(row => row.room).filter(Boolean);

        if (room_names.length === 0) {
            frm.doc.leased_rooms.forEach(row => { row.size = 0; row.monthly_total = 0; });
            frm.set_value('payment_amount', 0);
            frm.refresh_field('leased_rooms');
            return;
        }

         frappe.db.get_list('Rooms', {
            filters: { 'name': ['in', room_names] },
            fields: ['name', 'size']
        }).then(result => {
            let room_sizes = {};
            result.forEach(r => room_sizes[r.name] = parseFloat(r.size || 0));

            frm.doc.leased_rooms.forEach(row => {
                row.size = room_sizes[row.room] || 0;
                row.monthly_total = parseFloat(row.rent || 0) * row.size;
                total_payment += row.monthly_total;
            });
            frm.set_value('payment_amount', total_payment);
            frm.refresh_field('leased_rooms');
        }).catch(error => {
            console.error("Error fetching room sizes:", error);
            frappe.show_alert({message: __('Error calculating payment amount.'), indicator: 'red'});
            frm.doc.leased_rooms.forEach(row => { row.size = 0; row.monthly_total = 0; });
            frm.set_value('payment_amount', 0);
            frm.refresh_field('leased_rooms');
        });
    }
});

frappe.ui.form.on('Leased Rooms', {
    room: function(frm, cdt, cdn) {
        frm.trigger('calculate_all_rooms_total');
    },
    rent: function(frm, cdt, cdn) {
         frm.trigger('calculate_all_rooms_total');
    },
    leased_rooms_add: function(frm, cdt, cdn) {
        setTimeout(() => {
            frm.trigger('calculate_all_rooms_total');
        }, 100);
    },
    leased_rooms_remove: function(frm, cdt, cdn) {
        frm.trigger('calculate_all_rooms_total');
    }
});