/** @odoo-module */

import { ClosePosPopup } from "@point_of_sale/app/components/popups/closing_popup/closing_popup";
import { user } from "@web/core/user";
import { patch } from "@web/core/utils/patch";
import { onWillStart } from "@odoo/owl";

patch(ClosePosPopup.prototype, {
    setup() {
        super.setup(...arguments/odoo1);

        this.has_daily_sale_report = false;

        onWillStart(async () => {
            const result = await this.env.services.orm.call(
                "res.users",
                "has_daily_sale_report_group",
                [user.userId]
            );

            this.has_daily_sale_report = result;
        });
    },
});