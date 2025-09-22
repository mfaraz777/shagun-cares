frappe.provide("frappe");

frappe.ModuleEditor = class CustomModuleEditor {
    constructor(frm, wrapper, disable) {
        this.frm = frm;
        this.wrapper = wrapper;
        this.disable = disable;
        this.allowed_modules = [];
        this.initialized = false; // Track initialization status

        // Initialize immediately but don't show until ready
        this.init_multicheck();
        this.init();
    }

    async init() {
        await this.fetch_allowed_modules();
        this.initialized = true;
        await this.show();
    }

    async fetch_allowed_modules() {
        try {
            const doc = await frappe.db.get_doc("Shagun Allowed Modules");
            this.allowed_modules = doc.modules.map(m => m.module);
        } catch (error) {
            console.error('Error fetching allowed modules:', error);
            this.allowed_modules = [];
        }
    }

    init_multicheck() {
        this.multicheck = frappe.ui.form.make_control({
            parent: this.wrapper,
            df: {
                fieldname: "block_modules",
                fieldtype: "MultiCheck",
                select_all: true,
                columns: "15rem",
                get_data: () => this.get_multicheck_data(),
                on_change: () => {
                    this.set_modules_in_table();
                    this.frm.dirty();
                },
            },
            render_input: true,
        });
    }

    async get_multicheck_data() {
        // Wait for initialization if not ready
        if (!this.initialized) {
            await this.fetch_allowed_modules();
        }

        const block_modules = (this.frm.doc.block_modules || []).map(r => r.module);
        
        return this.allowed_modules.map(module => ({
            label: __(module),
            value: module,
            checked: !block_modules.includes(module),
            disabled: this.disable // Add disable state to individual options
        }));
    }

    async show() {
        if (!this.initialized) {
            await this.fetch_allowed_modules();
        }

        const all_modules = this.frm.doc.__onload.all_modules || [];
        const block_modules = (this.frm.doc.block_modules || []).map(r => r.module);
        const absolute_blocked_modules = all_modules.filter(m => !this.allowed_modules.includes(m));

        const combined_blocked_modules = [...new Set([...block_modules, ...absolute_blocked_modules])];
        this.multicheck.selected_options = all_modules.filter(m => !combined_blocked_modules.includes(m));
        
        this.multicheck.refresh_input();
        this.set_enable_disable();
    }

    set_enable_disable() {
        // Use the disable state from the control options instead of manual DOM manipulation
        this.multicheck.df.disabled = this.disable;
        this.multicheck.refresh();
    }

    set_modules_in_table() {
        const all_modules = this.frm.doc.__onload.all_modules || [];
        const absolute_blocked_modules = all_modules.filter(m => !this.allowed_modules.includes(m));
        const unchecked_options = this.multicheck.get_unchecked_options();

        // Clear existing blocks except for absolute blocked modules
        this.frm.doc.block_modules = this.frm.doc.block_modules?.filter(d => 
            absolute_blocked_modules.includes(d.module)
        ) || [];

        // Add new unchecked modules
        unchecked_options.forEach(module => {
            if (!this.frm.doc.block_modules.find(d => d.module === module)) {
                const row = frappe.model.add_child(this.frm.doc, "Block Module", "block_modules");
                row.module = module;
            }
        });

        // Ensure absolute blocked modules are always present
        absolute_blocked_modules.forEach(module => {
            if (!this.frm.doc.block_modules.find(d => d.module === module)) {
                const row = frappe.model.add_child(this.frm.doc, "Block Module", "block_modules");
                row.module = module;
            }
        });

        this.frm.refresh_field("block_modules");
    }
};