import { useState, useEffect } from 'react';
import { createPortal } from 'react-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  X,
  Calendar,
  DollarSign,
  MapPin,
  User,
  TrendingUp,
  TrendingDown,
  FolderOpen,
  Clock,
  Target,
  BarChart3,
  Users,
  Briefcase,
  FileText
} from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';
import { tasks, risks } from '@/mock';
import { DynamicChart } from '@/components/ui/DynamicChart';
import { getStatusColor } from '@/lib/colors';
import {
  calculateRemainingBudget,
  calculateBudgetUtilization,
  calculateCostVariationPercentage,
} from '@/lib/calculations';
import { EmptyState } from '@/components/ui/EmptyState';
import { AddContractorModal } from '@/components/procurement/AddContractorModal';
import { CreatePackageModal } from '@/components/packages/CreatePackageModal';
import { CreateContractModal } from '@/components/contracts/CreateContractModal';
import { VariationsTab } from '@/components/projects/VariationsTab';
import Button from '@/components/ui/Button';
import { toast } from 'sonner';

import client from '@/api/client';

export const ProjectDetailModal = ({ isOpen, onClose, project, contractors = [], onAddContractor }) => {
  if (!isOpen || !project) return null;

  const [activeTab, setActiveTab] = useState('overview');
  const [isAddContractorModalOpen, setIsAddContractorModalOpen] = useState(false);
  const [isCreatePackageModalOpen, setIsCreatePackageModalOpen] = useState(false);
  const [isCreateContractModalOpen, setIsCreateContractModalOpen] = useState(false);

  const [realPackages, setRealPackages] = useState([]);
  const [realContracts, setRealContracts] = useState([]);
  const [loadingPackages, setLoadingPackages] = useState(false);
  const [loadingContracts, setLoadingContracts] = useState(false);

  // Fetch Data
  const fetchPackages = async () => {
    setLoadingPackages(true);
    try {
      const res = await client.get(`/projects/packages/?project=${project.id}`);
      setRealPackages(res.data.results || res.data);
    } catch (err) {
      console.error("Failed to load packages", err);
    } finally {
      setLoadingPackages(false);
    }
  };

  const fetchContracts = async () => {
    setLoadingContracts(true);
    try {
      const res = await client.get(`/contracts/?project=${project.id}`);
      setRealContracts(res.data.results || res.data);
    } catch (err) {
      console.error("Failed to load contracts", err);
    } finally {
      setLoadingContracts(false);
    }
  };

  useEffect(() => {
    if (isOpen && project) {
      fetchPackages();
      fetchContracts();
    }
  }, [isOpen, project]);

  const handleCreatePackage = async (pkgData) => {
    try {
      await client.post('/projects/packages/', pkgData);
      toast.success("Package created!");
      fetchPackages();
      setIsCreatePackageModalOpen(false);
    } catch (err) {
      console.error(err);
      toast.error("Failed to create package");
    }
  };

  const handleCreateContract = async (data) => {
    try {
      await client.post('/contracts/', data);
      toast.success("Contract created!");
      fetchContracts();
      setIsCreateContractModalOpen(false);
    } catch (err) {
      console.error(err);
      toast.error("Failed to create contract");
    }
  };

  // Handle Escape key
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape' && !isAddContractorModalOpen && !isCreatePackageModalOpen && !isCreateContractModalOpen) {
        onClose();
      }
    };

    if (isOpen) {
      window.addEventListener('keydown', handleEscape);
    }
    return () => window.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose, isAddContractorModalOpen, isCreatePackageModalOpen, isCreateContractModalOpen]);

  const projectTasks = tasks.filter((task) => task.projectId === project.id);
  const projectRisks = risks.filter((risk) => risk.projectId === project.id);

  const budgetUtilization = calculateBudgetUtilization(project.budget, project.spent);
  const budgetRemaining = calculateRemainingBudget(project.budget, project.spent, 0);
  const costVariancePercentage = calculateCostVariationPercentage(project.budget, project.spent);

  const statusColors = getStatusColor(project.status);

  const formatCurrency = (amount) => {
    if (!amount) return '₹0.00';
    if (amount >= 10000000) return `₹${(amount / 10000000).toFixed(2)} Cr`;
    if (amount >= 100000) return `₹${(amount / 100000).toFixed(2)} L`;
    return `₹${amount.toLocaleString()}`;
  };

  // Calculate days remaining
  const endDate = new Date(project.end_date || new Date());
  const today = new Date();
  const daysRemaining = Math.ceil((endDate.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
  const isOverdue = daysRemaining < 0;

  // Generate budget history
  const budgetHistory = Array.from({ length: 6 }, (_, i) => {
    const date = new Date();
    date.setMonth(date.getMonth() - (5 - i));
    const monthName = date.toLocaleDateString('en-US', { month: 'short' });
    const monthlySpend = project.spent / 6;
    return {
      month: monthName,
      spent: monthlySpend * (i + 1),
      budget: (project.budget / 6) * (i + 1),
    };
  });

  const riskImpactCounts = projectRisks.reduce((acc, risk) => {
    acc[risk.impact] = (acc[risk.impact] || 0) + 1;
    return acc;
  }, {});

  const modalContent = (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, backdropFilter: 'blur(0px)' }}
        animate={{ opacity: 1, backdropFilter: 'blur(12px)' }}
        exit={{ opacity: 0, backdropFilter: 'blur(0px)' }}
        transition={{ duration: 0.3, ease: 'easeInOut' }}
        className="fixed inset-0 z-[50] flex items-center justify-center p-4 bg-black/60"
        style={{ backdropFilter: 'blur(12px)', WebkitBackdropFilter: 'blur(12px)' }}
        onClick={onClose}
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          exit={{ opacity: 0, scale: 0.95 }}
          transition={{ duration: 0.3, ease: 'easeInOut' }}
          className="w-full h-full max-w-7xl max-h-[95vh] overflow-y-auto bg-white rounded-lg shadow-2xl"
          onClick={(e) => e.stopPropagation()}
        >
          {/* Header */}
          <div className="sticky top-0 z-10 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className={`p-3 rounded-full ${statusColors.bg}`}>
                <FolderOpen className={statusColors.text} size={28} />
              </div>
              <div>
                <h2 className="text-2xl font-bold text-primary-950">{project.name}</h2>
                <div className="flex items-center gap-2 mt-1">
                  <span className="text-sm text-gray-600">{project.category}</span>
                  <span className="w-1 h-1 bg-gray-300 rounded-full"></span>
                  <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${statusColors.bg} ${statusColors.text}`}>
                    {project.status}
                  </span>
                </div>
              </div>
            </div>
            <button onClick={onClose} className="p-2 rounded-md hover:bg-gray-100 transition-colors">
              <X size={24} />
            </button>
          </div>

          {/* Tab Navigation */}
          <div className="px-6 border-b border-slate-200 bg-white sticky top-[88px] z-10">
            <div className="flex gap-6 overflow-x-auto">
              {['Overview', 'Packages', 'Contracts', 'Variations', 'Procurements', 'Budget', 'Risks'].map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab.toLowerCase())}
                  className={`py-3 text-sm font-medium border-b-2 transition-colors whitespace-nowrap ${activeTab === tab.toLowerCase()
                    ? 'border-primary-600 text-primary-600'
                    : 'border-transparent text-slate-500 hover:text-slate-700'
                    }`}
                >
                  {tab}
                </button>
              ))}
            </div>
          </div>

          {/* Content */}
          <div className="p-6 space-y-6">

            {activeTab === 'overview' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
                {/* ... existing overview content ... */}
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <Card>
                    <CardContent className="p-4">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-gray-600 mb-1">Project Progress</p>
                          <p className="text-2xl font-bold text-primary-950">{project.progress || 0}%</p>
                        </div>
                        <Target className="text-primary-600" size={32} />
                      </div>
                      <div className="mt-3 w-full h-2 bg-gray-200 rounded-full">
                        <div
                          className={`h-2 rounded-full ${project.progress === 100 ? 'bg-success-600' : project.progress >= 50 ? 'bg-primary-600' : 'bg-warning-500'}`}
                          style={{ width: `${project.progress || 0}%` }}
                        />
                      </div>
                    </CardContent>
                  </Card>
                  <Card>
                    <CardContent className="p-4">
                      <div className="flex items-center justify-between">
                        <div>
                          <p className="text-sm text-gray-600 mb-1">Budget Utilization</p>
                          <p className="text-2xl font-bold text-primary-950">{budgetUtilization.toFixed(1)}%</p>
                        </div>
                        <DollarSign className="text-primary-600" size={32} />
                      </div>
                      <div className="mt-3 w-full h-2 bg-gray-200 rounded-full">
                        <div className={`h-2 rounded-full ${budgetUtilization > 90 ? 'bg-error-600' : 'bg-success-600'}`} style={{ width: `${Math.min(budgetUtilization, 100)}%` }} />
                      </div>
                    </CardContent>
                  </Card>
                </div>


                <Card>
                  <CardHeader><CardTitle className="flex items-center gap-2"><BarChart3 size={20} /> Project Overview</CardTitle></CardHeader>
                  <CardContent className="space-y-4">
                    <p className="text-gray-700 leading-relaxed">{project.description}</p>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {activeTab === 'packages' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-lg font-bold text-slate-900">Work Packages</h3>
                  <Button onClick={() => setIsCreatePackageModalOpen(true)}>+ Create Package</Button>
                </div>

                {loadingPackages ? <p>Loading...</p> : realPackages.length > 0 ? (
                  <div className="grid grid-cols-1 gap-4 max-h-[500px] overflow-y-auto pr-2">
                    {realPackages.map((pkg) => (
                      <Card key={pkg.id}>
                        <CardContent className="p-4">
                          <div className="flex justify-between items-start mb-2">
                            <div>
                              <h4 className="font-semibold text-lg text-slate-900">{pkg.name}</h4>
                              {pkg.description && <p className="text-sm text-slate-500 mb-2">{pkg.description}</p>}
                            </div>
                            <span className="px-2 py-1 bg-blue-50 text-blue-700 text-xs font-medium rounded-full shrink-0">{pkg.status}</span>
                          </div>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-y-2 gap-x-4 text-sm text-slate-600 bg-slate-50 p-3 rounded-lg">
                            <div className="flex flex-col"><span className="text-xs text-slate-400 uppercase font-medium">Agreement No.</span><span className="font-medium text-slate-700">{pkg.agreementNo || '-'}</span></div>
                            <div className="flex flex-col"><span className="text-xs text-slate-400 uppercase font-medium">Completion %</span><span className="font-medium text-slate-700">{pkg.completion_percentage}%</span></div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <EmptyState icon={FolderOpen} title="No Packages" description="Create packages to assign work." />
                )}
              </motion.div>
            )}

            {activeTab === 'contracts' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-lg font-bold text-slate-900">Project Contracts</h3>
                  <Button onClick={() => setIsCreateContractModalOpen(true)}>+ New Contract</Button>
                </div>

                {loadingContracts ? <p>Loading...</p> : realContracts.length > 0 ? (
                  <div className="grid grid-cols-1 gap-4">
                    {realContracts.map((contract) => (
                      <Card key={contract.id}>
                        <CardContent className="p-4 flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
                          <div>
                            <h4 className="font-semibold text-lg text-slate-900">{contract.vendor_name}</h4>
                            <p className="text-sm text-slate-500">#{contract.contract_number}</p>
                          </div>
                          <div className="text-right">
                            <p className="text-lg font-bold text-emerald-600">{formatCurrency(contract.value)}</p>
                            <span className={`text-xs px-2 py-1 rounded-full ${contract.status === 'ACTIVE' ? 'bg-green-100 text-green-700' : 'bg-gray-100'}`}>{contract.status}</span>
                          </div>
                          <div className="text-sm text-slate-500">
                            {new Date(contract.start_date).toLocaleDateString()} - {new Date(contract.end_date).toLocaleDateString()}
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                ) : (
                  <EmptyState icon={FileText} title="No Contracts" description="No contracts linked to this project." />
                )}
              </motion.div>
            )}

            {activeTab === 'variations' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
                <VariationsTab project={project} />
              </motion.div>
            )}

            {activeTab === 'procurements' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
                <div className="flex justify-between items-center">
                  <h3 className="text-lg font-bold text-slate-900">Contractors & Procurements</h3>
                  <Button onClick={() => setIsAddContractorModalOpen(true)}>+ Add Contractor</Button>
                </div>
                {contractors.length > 0 ? <div className="grid gap-4">{contractors.map(c => <Card key={c.id}><CardContent className="p-4">{c.contractorName}</CardContent></Card>)}</div> : <EmptyState icon={Briefcase} title="No Contractors" />}
              </motion.div>
            )}

            {activeTab === 'budget' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="space-y-6">
                <div className="p-4 bg-gray-50 rounded-lg"><p>Budget details go here...</p></div>
              </motion.div>
            )}

            {activeTab === 'risks' && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}>
                <div className="p-4 bg-gray-50 rounded-lg"><p>Risk details go here...</p></div>
              </motion.div>
            )}


          </div>
        </motion.div>

        <AddContractorModal
          isOpen={isAddContractorModalOpen}
          onClose={() => setIsAddContractorModalOpen(false)}
          onSave={onAddContractor}
        />
        <CreatePackageModal
          isOpen={isCreatePackageModalOpen}
          onClose={() => setIsCreatePackageModalOpen(false)}
          onSave={handleCreatePackage}
          preSelectedProjectId={project.id}
          projects={[project]}
        />
        <CreateContractModal
          isOpen={isCreateContractModalOpen}
          onClose={() => setIsCreateContractModalOpen(false)}
          onSave={handleCreateContract}
          preSelectedProjectId={project.id}
          projects={[project]}
        />
      </motion.div>
    </AnimatePresence>
  );

  return createPortal(modalContent, document.body);
};
