from rest_framework import serializers
from .models import Bill, BudgetEntry

class BillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Bill
        fields = '__all__'
        read_only_fields = ('id', 'created_at', 'updated_at', 'net_payable_amount')

    def validate(self, data):
        """
        Auto-calculate net amount.
        Validate Bill Type based on User Role.
        """
        user = self.context['request'].user
        bill_type = data.get('bill_type')

        # RBAC for Bill Type
        if user.role == 'EPC_Contractor' and bill_type and bill_type != 'RA':
            raise serializers.ValidationError("Contractors can only submit RA Bills.")
        
        # Financial Calculation
        if all(k in data for k in ['gross_amount', 'gst_amount']):
            gross = data.get('gross_amount', 0)
            gst = data.get('gst_amount', 0)
            tds = data.get('tds_amount', 0)
            cess = data.get('labour_cess_amount', 0)
            retention = data.get('retention_amount', 0)
            other = data.get('other_deductions', 0)
            
            data['net_payable_amount'] = (gross + gst) - (tds + cess + retention + other)
        
        return data


class BudgetEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetEntry
        fields = '__all__'
