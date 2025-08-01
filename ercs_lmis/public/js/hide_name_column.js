frappe.listview_settings['*'] = {
    onload: function(listview) {
        listview.columns = listview.columns.filter(col => col.fieldname !== 'name');
        console.log('listview_settings onload');
    }
};
