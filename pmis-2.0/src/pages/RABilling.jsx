

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
    IndianRupee,
    Plus,
    Search,
    Download,
    FileText,
    Calculator,
    Printer,
    CheckCircle2,
    Check,
    Gavel,
    XCircle
} from 'lucide-react';
import { Card } from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { GenerateBillModal } from '@/components/billing/GenerateBillModal';
import { toast } from 'sonner';
import client from '@/api/client';
import { useAuth } from '@/contexts/AuthContext';

const RABilling = () => {
    const { user } = useAuth();
    const [bills, setBills] = useState([]);
    const [loading, setLoading] = useState(true);
    const [searchQuery, setSearchQuery] = useState('');
    const [isGenerateModalOpen, setIsGenerateModalOpen] = useState(false);

    const fetchBills = async () => {
        try {
            const res = await client.get('/finance/bills/');
            setBills(res.data.results || res.data);
        } catch (error) {
            console.error(error);
            toast.error("Failed to load bills");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchBills();
    }, []);

    const handleAction = async (id, action) => {
        try {
            await client.post(`/finance/bills/${id}/${action}/`);
            toast.success(`Bill ${action}ed successfully`);
            fetchBills();
        } catch (error) {
            console.error(error);
            toast.error(`Failed to ${action} bill`);
        }
    };

    const handleGenerateBill = async (data) => {
        try {
            await client.post('/finance/bills/', { ...data, bill_type: 'RA' });
            toast.success("RA Bill Generated Successfully");
            setIsGenerateModalOpen(false);
            fetchBills();
        } catch (error) {
            toast.error("Failed to generate bill");
        }
    };

    const filteredBills = bills.filter(bill =>
        bill.bill_number?.toLowerCase().includes(searchQuery.toLowerCase()) ||
        bill.project_name?.toLowerCase().includes(searchQuery.toLowerCase())
    );

    const canVerify = (bill) => (user?.role === 'PMNC_Team' || user?.role === 'Assistant_Engineer') && bill.status === 'SUBMITTED';
    const canApprove = (bill) => (user?.role === 'SPV_Official') && bill.status === 'VERIFIED';

    return (
        <div className="p-6 space-y-6 print:hidden">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                <div>
                    <h1 className="text-3xl font-heading font-bold text-slate-900">RA Billing Register</h1>
                    <p className="text-slate-500 mt-1">Manage Contractor Running Account Bills</p>
                </div>
                <div className="flex gap-2">
                    <Button
                        onClick={() => setIsGenerateModalOpen(true)}
                        className="flex items-center gap-2 bg-primary-950 text-white hover:bg-primary-900 shadow-lg"
                    >
                        <Plus size={18} /> Generate New Bill
                    </Button>
                </div>
            </div>

            {/* List */}
            {filteredBills.length > 0 ? (
                <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
                    <div className="overflow-x-auto">
                        <table className="w-full text-left text-sm">
                            <thead className="bg-slate-50 border-b border-slate-200">
                                <tr>
                                    <th className="px-6 py-4 font-semibold text-slate-700">Bill No</th>
                                    <th className="px-6 py-4 font-semibold text-slate-700">Date</th>
                                    <th className="px-6 py-4 font-semibold text-slate-700">Project</th>
                                    <th className="px-6 py-4 font-semibold text-slate-700 text-right">Net Payable</th>
                                    <th className="px-6 py-4 font-semibold text-slate-700">Status</th>
                                    <th className="px-6 py-4 font-semibold text-slate-700 text-right">Actions</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {filteredBills.map((bill) => (
                                    <motion.tr
                                        key={bill.id}
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        className="hover:bg-slate-50/50 transition-colors"
                                    >
                                        <td className="px-6 py-4 font-mono font-medium text-slate-600">{bill.bill_number}</td>
                                        <td className="px-6 py-4 text-slate-600">{new Date(bill.bill_date).toLocaleDateString()}</td>
                                        <td className="px-6 py-4 font-medium text-slate-900">{bill.project_name || 'N/A'}</td>
                                        <td className="px-6 py-4 text-right font-bold text-emerald-600">
                                            {new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(bill.net_payable_amount)}
                                        </td>
                                        <td className="px-6 py-4">
                                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${bill.status === 'APPROVED' ? 'bg-green-100 text-green-700' :
                                                    bill.status === 'VERIFIED' ? 'bg-blue-100 text-blue-700' :
                                                        bill.status === 'SUBMITTED' ? 'bg-yellow-100 text-yellow-800' :
                                                            bill.status === 'REJECTED' ? 'bg-red-100 text-red-700' :
                                                                'bg-gray-100 text-gray-700'
                                                }`}>
                                                {bill.status}
                                            </span>
                                        </td>
                                        <td className="px-6 py-4 text-right flex justify-end gap-2">
                                            {/* Contractor Actions: Delete if Submitted/Draft (Matrix Rule: Edit/Delete) */}
                                            {user?.role === 'EPC_Contractor' && (bill.status === 'SUBMITTED' || bill.status === 'DRAFT') && (
                                                <Button size="sm" onClick={() => handleAction(bill.id, 'delete')} className="bg-red-50 text-red-600 hover:bg-red-100" title="Delete Bill">
                                                    <XCircle size={16} />
                                                </Button>
                                            )}

                                            {/* AE Actions: Verify if Submitted */}
                                            {canVerify(bill) && (
                                                <Button size="sm" onClick={() => handleAction(bill.id, 'verify')} className="bg-blue-600 hover:bg-blue-700 text-white" title="Verify Bill">
                                                    <CheckCircle2 size={16} className="mr-1" /> Verify
                                                </Button>
                                            )}

                                            {/* Admin View: Pending Verification (if Submitted) */}
                                            {user?.role === 'SPV_Official' && bill.status === 'SUBMITTED' && (
                                                <span className="text-xs text-orange-600 font-medium italic">Pending Verification</span>
                                            )}

                                            {/* Admin Actions: Approve/Reject if Verified */}
                                            {canApprove(bill) && (
                                                <div className="flex gap-1">
                                                    <Button size="sm" onClick={() => handleAction(bill.id, 'approve')} className="bg-green-600 hover:bg-green-700 text-white" title="Approve Bill">
                                                        <Gavel size={16} className="mr-1" /> Approve
                                                    </Button>
                                                    <Button size="sm" onClick={() => handleAction(bill.id, 'reject')} className="bg-red-600 hover:bg-red-700 text-white" title="Reject Bill">
                                                        <XCircle size={16} />
                                                    </Button>
                                                </div>
                                            )}
                                        </td>
                                    </motion.tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            ) : (
                <EmptyState
                    icon={Calculator}
                    title="No RA Bills Generated"
                    description={searchQuery ? "No bills match your search." : "Generate your first RA Bill to get started."}
                    actionLabel="Generate New Bill"
                    onAction={() => setIsGenerateModalOpen(true)}
                />
            )}

            <GenerateBillModal
                isOpen={isGenerateModalOpen}
                onClose={() => setIsGenerateModalOpen(false)}
                onSave={handleGenerateBill}
            />
        </div>
    );
};

export default RABilling;
