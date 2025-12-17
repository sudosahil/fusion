import { useState, useEffect } from 'react';
import { Card, CardContent } from '@/components/ui/Card';
import Button from '@/components/ui/Button';
import { EmptyState } from '@/components/ui/EmptyState';
import { useAuth } from '@/contexts/AuthContext';
import client from '@/api/client';
import { toast } from 'sonner';
import { FileText, CheckCircle2, Gavel, Plus, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

export const VariationsTab = ({ project, onUpdate }) => {
    const { user } = useAuth();
    const [variations, setVariations] = useState([]);
    const [loading, setLoading] = useState(false);
    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [formData, setFormData] = useState({ description: '', reason: '', amount: '' });

    const fetchVariations = async () => {
        setLoading(true);
        try {
            const res = await client.get(`/projects/variations/?project=${project.id}`);
            setVariations(res.data.results || res.data);
        } catch (err) {
            console.error(err);
            toast.error("Failed to load variations");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchVariations();
    }, [project.id]);

    const handleCreate = async (e) => {
        e.preventDefault();
        try {
            await client.post('/projects/variations/', { ...formData, project: project.id });
            toast.success("Variation Requested");
            setIsCreateOpen(false);
            fetchVariations();
        } catch (err) {
            toast.error("Failed to request variation");
        }
    };

    const handleAction = async (id, action) => {
        try {
            await client.post(`/projects/variations/${id}/${action}/`);
            toast.success(`Variation ${action}ed`);
            fetchVariations();
            if (action === 'approve' && onUpdate) onUpdate(); // Refresh project details for budget
        } catch (err) {
            toast.error(`Failed to ${action}`);
        }
    };

    const formatCurrency = (amount) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' }).format(amount);

    const getStatusColor = (status) => {
        switch (status) {
            case 'APPROVED': return 'bg-green-100 text-green-700';
            case 'VERIFIED': return 'bg-blue-100 text-blue-700';
            case 'REQUESTED': return 'bg-yellow-100 text-yellow-800';
            case 'REJECTED': return 'bg-red-100 text-red-700';
            default: return 'bg-gray-100 text-gray-700';
        }
    };

    return (
        <div className="space-y-4">
            <div className="flex justify-between items-center">
                <h3 className="text-lg font-bold text-slate-900">Scope Variations</h3>
                {user?.role === 'EPC_Contractor' && (
                    <Button onClick={() => setIsCreateOpen(true)} className="bg-primary-950 text-white">
                        <Plus size={16} className="mr-2" /> New Variation
                    </Button>
                )}
            </div>

            {loading ? <p>Loading...</p> : variations.length > 0 ? (
                <div className="space-y-4">
                    {variations.map((v) => (
                        <Card key={v.id}>
                            <CardContent className="p-4">
                                <div className="flex flex-col md:flex-row justify-between gap-4">
                                    <div className="flex-1">
                                        <div className="flex items-start justify-between mb-2">
                                            <h4 className="font-semibold text-slate-900">{v.description}</h4>
                                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(v.status)}`}>
                                                {v.status}
                                            </span>
                                        </div>
                                        <p className="text-sm text-slate-600 mb-1"><span className="font-medium">Reason:</span> {v.reason}</p>
                                        <p className="text-sm font-bold text-slate-900">Amount: {formatCurrency(v.amount)}</p>

                                        {/* Admin Budget Preview */}
                                        {user?.role === 'SPV_Official' && v.status === 'VERIFIED' && (
                                            <div className="mt-2 p-2 bg-blue-50 border border-blue-100 rounded text-xs text-blue-800">
                                                <strong>Budget Impact:</strong> {formatCurrency(Number(project.budget))} &rarr; <span className="font-bold">{formatCurrency(Number(project.budget) + Number(v.amount))}</span>
                                            </div>
                                        )}
                                    </div>

                                    <div className="flex items-center gap-2">
                                        {/* AE Verify */}
                                        {(user?.role === 'Assistant_Engineer' || user?.role === 'PMNC_Team') && v.status === 'REQUESTED' && (
                                            <Button size="sm" onClick={() => handleAction(v.id, 'verify')} className="bg-blue-600 text-white">
                                                <CheckCircle2 size={16} className="mr-1" /> Verify
                                            </Button>
                                        )}

                                        {/* Admin Approve */}
                                        {user?.role === 'SPV_Official' && v.status === 'VERIFIED' && (
                                            <Button size="sm" onClick={() => handleAction(v.id, 'approve')} className="bg-green-600 text-white">
                                                <Gavel size={16} className="mr-1" /> Approve
                                            </Button>
                                        )}
                                    </div>
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </div>
            ) : (
                <EmptyState icon={FileText} title="No Variations" description="No scope changes requested." />
            )}

            {/* Create Modal */}
            <AnimatePresence>
                {isCreateOpen && (
                    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm">
                        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }} className="bg-white rounded-lg shadow-xl w-full max-w-md overflow-hidden">
                            <div className="px-6 py-4 border-b border-gray-100 flex justify-between items-center">
                                <h3 className="font-bold text-lg">Request Variation</h3>
                                <button onClick={() => setIsCreateOpen(false)}><X size={20} /></button>
                            </div>
                            <form onSubmit={handleCreate} className="p-6 space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                                    <input required className="w-full px-3 py-2 border rounded-md" value={formData.description} onChange={e => setFormData({ ...formData, description: e.target.value })} />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">Reason (Technical Justification)</label>
                                    <textarea required className="w-full px-3 py-2 border rounded-md" rows="3" value={formData.reason} onChange={e => setFormData({ ...formData, reason: e.target.value })} />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium text-gray-700 mb-1">Amount Increase</label>
                                    <input type="number" step="0.01" required className="w-full px-3 py-2 border rounded-md" value={formData.amount} onChange={e => setFormData({ ...formData, amount: e.target.value })} />
                                </div>
                                <div className="flex justify-end gap-2 mt-4">
                                    <Button type="button" variant="outline" onClick={() => setIsCreateOpen(false)}>Cancel</Button>
                                    <Button type="submit">Submit Request</Button>
                                </div>
                            </form>
                        </motion.div>
                    </div>
                )}
            </AnimatePresence>
        </div>
    );
};
