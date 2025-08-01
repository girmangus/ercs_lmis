frappe.ui.form.on('Payment', {
    onload: function(frm) {
        if (frm.is_new()) {
            setTimeout(() => {
                const save_btn = frm.page.buttons['Save'];
                if (save_btn) {
                    save_btn.innerHTML = 'Make Payment';
                }
            }, 800);
        }
    }
});

