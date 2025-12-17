import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Loader2 } from 'lucide-react';
import Button from '@/components/ui/Button';
import { toast } from 'sonner';
import client from '@/api/client';
import { SmartInput } from '@/components/ui/SmartInput';

export const CreateProjectModal = ({ isOpen, onClose, onProjectCreated }) => {
  const [loading, setLoading] = useState(false);
  const [contractors, setContractors] = useState([]);

  const [formData, setFormData] = useState({
    name: "",
    description: "",
    category: "Infrastructure",
    epc_contractor: "",
    budget: "",
    start_date: "",
    end_date: "",
    address: ""
  });

  // Fetch contractors when open
  useEffect(() => {
    if (isOpen) {
      client.get('/users/?role=EPC_Contractor')
        .then(res => setContractors(res.data.results || res.data))
        .catch(err => console.error("Failed to load contractors", err));
    }
  }, [isOpen]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await client.post('/projects/', formData);
      toast.success("Project created successfully!");
      if (onProjectCreated) onProjectCreated();
      onClose();
    } catch (error) {
      console.error(error);
      toast.error("Failed to create project");
    } finally {
      setLoading(false);
    }
  };

  const handleBackdropClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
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
        onClick={handleBackdropClick}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 20 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 20 }}
          className="w-full max-w-2xl bg-white rounded-2xl shadow-xl overflow-hidden flex flex-col max-h-[90vh]"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-white z-10">
            <div>
              <h2 className="text-2xl font-bold text-slate-900">Create New Project</h2>
              <p className="text-sm text-slate-500">Enter project details</p>
            </div>
            <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-full transition-colors">
              <X size={24} className="text-slate-500" />
            </button>
          </div>

          {/* Form Content */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            <div className="grid grid-cols-1 gap-6">

              <SmartInput
                label="Project Name"
                value={formData.name}
                onChange={(val) => setFormData({ ...formData, name: val })}
                placeholder="Enter project name"
              />

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
                <textarea
                  className="w-full p-2 border border-slate-200 rounded-lg focus:outline-primary-500 min-h-[100px]"
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="Project description..."
                />
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Category</label>
                  <select
                    className="w-full p-2 border border-slate-200 rounded-lg bg-white"
                    value={formData.category}
                    onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                  >
                    <option value="Infrastructure">Infrastructure</option>
                    <option value="Building">Building</option>
                    <option value="Roads">Roads</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">EPC Contractor</label>
                  <select
                    className="w-full p-2 border border-slate-200 rounded-lg bg-white"
                    value={formData.epc_contractor}
                    onChange={(e) => setFormData({ ...formData, epc_contractor: e.target.value })}
                  >
                    <option value="">Select Contractor</option>
                    {contractors.map(c => (
                      <option key={c.id} value={c.id}>{c.username}</option>
                    ))}
                  </select>
                </div>
              </div>

              <SmartInput
                label="Budget (INR)"
                type="number"
                value={formData.budget}
                onChange={(val) => setFormData({ ...formData, budget: val })}
                placeholder="0.00"
              />

              <SmartInput
                label="Address/Location"
                value={formData.address}
                onChange={(val) => setFormData({ ...formData, address: val })}
                placeholder="Project Location"
              />

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Start Date</label>
                  <input
                    type="date"
                    className="w-full p-2 border border-slate-200 rounded-lg"
                    value={formData.start_date}
                    onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">End Date</label>
                  <input
                    type="date"
                    className="w-full p-2 border border-slate-200 rounded-lg"
                    value={formData.end_date}
                    onChange={(e) => setFormData({ ...formData, end_date: e.target.value })}
                  />
                </div>
              </div>

            </div>
          </div>

          {/* Footer */}
          <div className="p-6 border-t border-slate-100 bg-slate-50 flex justify-end gap-3">
            <Button variant="outline" onClick={onClose} disabled={loading}>
              Cancel
            </Button>
            <Button onClick={handleSubmit} disabled={loading} className="bg-primary-950 text-white hover:bg-primary-900">
              {loading ? <Loader2 className="animate-spin" /> : 'Create Project'}
            </Button>
          </div>

        </motion.div>
      </motion.div>
    </AnimatePresence>,
    document.body
  );
}
