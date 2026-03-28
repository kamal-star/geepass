frappe.query_reports["Purchase Order Analysis"] = {
    filters: [
        {
            fieldname: "company",
            label: __("Company"),
            fieldtype: "Link",
            options: "Company",
            reqd: 1,
            default: frappe.defaults.get_default("company"),
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.get_today(),
        },
        {
            fieldname: "project",
            label: __("Project"),
            fieldtype: "Link",
            options: "Project",
        },
        {
            fieldname: "name",
            label: __("Purchase Order"),
            fieldtype: "Link",
            options: "Purchase Order",
            get_query: () => ({ filters: { docstatus: 1 } }),
        },
        {
            fieldname: "status",
            label: __("Status"),
            fieldtype: "MultiSelectList",
            get_data() {
                return ["To Bill", "To Receive", "To Receive and Bill", "Completed"]
                    .map(s => ({ value: s, label: __(s) }));
            },
        },
        {
            fieldname: "group_by_po",
            label: __("Group by Purchase Order"),
            fieldtype: "Check",
            default: 0,
        },
    ],

    formatter(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        if (
            ["received_qty", "billed_amount"].includes(column.fieldname) &&
            data &&
            data[column.fieldname] > 0
        ) {
            value = `<span style="color:green">${value}</span>`;
        }

        return value;
    },
};

