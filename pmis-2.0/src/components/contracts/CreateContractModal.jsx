import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Loader2, FolderOpen, Calendar, DollarSign, User, FileText } from 'lucide-react';
import Button from '@/components/ui/Button';
import { toast } from 'sonner';
import { SmartInput } from '@/components/ui/SmartInput';

export const CreateContractModal = ({ isOpen, onClose, onSave, preSelectedProjectId, projects }) => {
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formData, setFormData] = useState({
        project: '',
        vendor_name: '',
        contract_number: '',
        value: '',
        start_date: '',
        end_date: '',
        description: '',
        scope_of_work: '',
        status: 'DRAFT'
    });
    const [errors, setErrors] = useState({});

    useEffect(() => {
        if (isOpen) {
            setFormData(prev => ({
                ...prev,
                project: preSelectedProjectId || '',
                vendor_name: '',
                contract_number: '',
                value: '',
                start_date: '',
                end_date: '',
                description: '',
                scope_of_work: '',
                status: 'DRAFT'
            }));
            setErrors({});
        }
    }, [isOpen, preSelectedProjectId]);

    const validate = () => {
        const newErrors = {};
        if (!formData.project) newErrors.project = 'Project is required';
        if (!formData.vendor_name) newErrors.vendor_name = 'Vendor Name is required';
        if (!formData.contract_number) newErrors.contract_number = 'Contract Number is required';
        if (!formData.value) newErrors.value = 'Contract Value is required';
        if (!formData.start_date) newErrors.start_date = 'Start Date is required';
        if (!formData.end_date) newErrors.end_date = 'End Date is required';
        setErrors(newErrors);
        return Object.keys(newErrors).length === 0;
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!validate()) return;
        setIsSubmitting(true);
        try {
            await onSave(formData);
            toast.success('Contract created successfully');
            onClose();
        } catch (error) {
            toast.error('Failed to create contract');
        } finally {
            setIsSubmitting(false);
        }
    };

    if (!isOpen) return null;

    return createPortal(
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/40 backdrop-blur-sm p-4"
            >
                <motion.div
                    initial={{ opacity: 0, scale: 0.95, y: 20 }}
                    animate={{ opacity: 1, scale: 1, y: 0 }}
                    exit={{ opacity: 0, scale: 0.95, y: 20 }}
                    className="w-full max-w-2xl bg-white rounded-2xl shadow-xl overflow-hidden flex flex-col max-h-[90vh]"
                >
                    <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-white z-10">
                        <div>
                            <h2 className="text-2xl font-bold text-slate-900">Create New Contract</h2>
                            <p className="text-sm text-slate-500">Enter contract details</p>
                        </div>
                        <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
                            <X size={24} className="text-slate-500" />
                        </button>
                    </div>

                    <div className="flex-1 overflow-y-auto p-6 space-y-6">
                        {/* Fields */}
                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Project *</label>
                            <div className="relative">
                                <select
                                    value={formData.project}
                                    onChange={(e) => setFormData({ ...formData, project: e.target.value })}
                                    disabled={!!preSelectedProjectId}
                                    className="w-full p-2 pl-10 border rounded-lg bg-white appearance-none"
                                >
                                    <option value="">-- Select Project --</option>
                                    {projects.map(p => <option key={p.id} value={p.id}>{p.name}</option>)}
                                </select>
                                <FolderOpen className="absolute left-3 top-2.5 text-slate-400" size={18} />
                            </div>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Contract Number *</label>
                                <input
                                    className={`w-full p-2 border rounded-lg ${errors.contract_number ? 'border-red-500' : ''}`}
                                    value={formData.contract_number}
                                    onChange={e => setFormData({ ...formData, contract_number: e.target.value })}
                                />
                                {errors.contract_number && <p className="text-xs text-red-500">{errors.contract_number}</p>}
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Vendor Name *</label>
                                <input
                                    className={`w-full p-2 border rounded-lg ${errors.vendor_name ? 'border-red-500' : ''}`}
                                    value={formData.vendor_name}
                                    onChange={e => setFormData({ ...formData, vendor_name: e.target.value })}
                                />
                                {errors.vendor_name && <p className="text-xs text-red-500">{errors.vendor_name}</p>}
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Contract Value (₹) *</label>
                            <input
                                type="number"
                                className={`w-full p-2 border rounded-lg ${errors.value ? 'border-red-500' : ''}`}
                                value={formData.value}
                                onChange={e => setFormData({ ...formData, value: e.target.value })}
                            />
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Start Date *</label>
                                <input
                                    type="date"
                                    className={`w-full p-2 border rounded-lg ${errors.start_date ? 'border-red-500' : ''}`}
                                    value={formData.start_date}
                                    onChange={e => setFormData({ ...formData, start_date: e.target.value })}
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">End Date *</label>
                                <input
                                    type="date"
                                    className={`w-full p-2 border rounded-lg ${errors.end_date ? 'border-red-500' : ''}`}
                                    value={formData.end_date}
                                    onChange={e => setFormData({ ...formData, end_date: e.target.value })}
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
                            <textarea
                                className="w-full p-2 border rounded-lg"
                                rows={2}
                                value={formData.description}
                                onChange={e => setFormData({ ...formData, description: e.target.value })}
                            />
                        </div>
                    </div>

                    <div className="p-6 border-t border-slate-100 bg-slate-50 flex justify-end gap-3">
                        <Button variant="outline" onClick={onClose} disabled={isSubmitting}>Cancel</Button>
                        <Button onClick={handleSubmit} disabled={isSubmitting} className="bg-primary-950 text-white hover:bg-primary-900">
                            {isSubmitting ? <Loader2 className="animate-spin" /> : 'Create Contract'}
                        </Button>
                    </div>
                </motion.div>
            </motion.div>
        </AnimatePresence>,
        document.body
    );
};
