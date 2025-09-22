from erpnext.buying.doctype.supplier_quotation.supplier_quotation import SupplierQuotation

class CustomSupplierQuotation(SupplierQuotation):

    def validate(self):
        super().validate()
        for quotation_item in self.items:
            if not quotation_item.custom_quoted_rate:
                quotation_item.custom_quoted_rate = quotation_item.rate