frappe.ui.form.on("SaaS Provisioning Request", {
	refresh(frm) {
		if (frm.is_new()) return;
		const actions = {
			Draft: ["Request Approval"],
			Requested: ["Approve", "Reject"],
			Approved: ["Start Work"],
			"In Progress": ["Complete", "Mark Failed"],
		};
		(actions[frm.doc.status] || []).forEach((label) => {
			frm.add_custom_button(__(label), () => show_action_dialog(frm, label));
		});
	},
});

function show_action_dialog(frm, label) {
	const action_map = {
		"Request Approval": "request",
		Approve: "approve",
		Reject: "reject",
		"Start Work": "start",
		Complete: "complete",
		"Mark Failed": "fail",
	};
	const action = action_map[label];
	const fields = [];
	if (action === "complete") {
		fields.push({ fieldname: "completion_reference", label: __("External Change / Deployment Reference"), fieldtype: "Data", reqd: 1 });
	}
	if (action === "fail" || action === "reject") {
		fields.push({ fieldname: "failure_reason", label: __("Reason"), fieldtype: "Small Text", reqd: 1 });
	}
	const run = (values = {}) => frappe.call({
		method: "namariq_saas.namariq_saas.doctype.saas_provisioning_request.saas_provisioning_request.transition",
		args: { name: frm.doc.name, action, ...values },
		freeze: true,
		callback(r) {
			if (!r.exc) frm.reload_doc();
		},
	});
	if (!fields.length) return run();
	const dialog = new frappe.ui.Dialog({
		title: __(label),
		fields,
		primary_action_label: __("Continue"),
		primary_action(values) {
			run(values);
			dialog.hide();
		},
	});
	dialog.show();
}
