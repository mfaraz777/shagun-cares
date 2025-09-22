frappe.query_reports["Item Price History by Supplier"] = {
    onload: function(report) {
        setTimeout(() => {
            report.refresh();

            const $limitField = $('div[data-fieldname="limit"] input');
            if ($limitField.length && !$limitField.attr('title')) {
                $limitField.attr('title', 'How many recent prices to show for the item?');
            }

        }, 100);
    },
    filters: [
        
        {
            fieldname: "supplier",
            label: "Supplier",
            fieldtype: "Link",
            options: "Supplier",
        },
		{
            fieldname: "item_code",
            label: "Item Code",
            fieldtype: "Link",
            options: "Item",
        },
        {
            fieldname: "limit",
            label: "How Many Prices?",
            fieldtype: "Int",
            default: 5,
            reqd: 1
        }
    ]
};
