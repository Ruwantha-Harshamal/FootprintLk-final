"use client";

import React from 'react';
import { 
  Dialog, 
  DialogContent, 
  DialogHeader, 
  DialogTitle, 
  DialogDescription,
  DialogFooter
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { ShieldAlert, Zap, CheckCircle2, Lock } from 'lucide-react';
import { useAuthStore } from '@/shared/store/authStore';
import { apiClient } from '@/shared/services/api';

interface UsageLimitModalProps {
  isOpen: boolean;
  onClose: () => void;
  featureName: string;
}

export function UsageLimitModal({ isOpen, onClose, featureName }: UsageLimitModalProps) {
  const { setUser } = useAuthStore();
  const [loading, setLoading] = React.useState(false);

  const handleUpgrade = async () => {
    setLoading(true);
    try {
      // Mock payment endpoint we created in the backend
      const response = await apiClient.post('/api/auth/mock-payment');
      if (response.user) {
        setUser(response.user);
        onClose();
      }
    } catch (error) {
      console.error('Upgrade error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="sm:max-w-[500px] bg-card border-primary/20 backdrop-blur-xl">
        <DialogHeader>
          <div className="flex items-center justify-center mb-4">
            <div className="relative">
              <div className="absolute inset-0 bg-primary/20 rounded-full blur-xl animate-pulse" />
              <div className="relative bg-background p-4 rounded-full border border-primary/30">
                <Lock className="h-8 w-8 text-primary" />
              </div>
            </div>
          </div>
          <DialogTitle className="text-2xl font-bold text-center text-primary">
            Trial Limit Reached
          </DialogTitle>
          <DialogDescription className="text-center text-muted-foreground text-lg">
            You've used your free search for <span className="text-foreground font-semibold underline decoration-primary/50">{featureName}</span>.
          </DialogDescription>
        </DialogHeader>

        <div className="py-6 space-y-4">
          <h4 className="text-sm font-medium uppercase tracking-wider text-muted-foreground">Why upgrade to Pro?</h4>
          <div className="grid gap-3">
            {[
              "Unlimited searches across all modules",
              "Advanced deep web analysis & monitoring",
              "Full risk scoring & personalized recommendations",
              "Bulk analysis and data export features"
            ].map((benefit, idx) => (
              <div key={idx} className="flex items-center gap-3 p-3 rounded-lg bg-primary/5 border border-primary/10">
                <CheckCircle2 className="h-5 w-5 text-primary shrink-0" />
                <span className="text-sm">{benefit}</span>
              </div>
            ))}
          </div>
        </div>

        <DialogFooter className="flex-col sm:flex-row gap-3 sm:gap-0">
          <Button variant="ghost" onClick={onClose} disabled={loading} className="w-full sm:w-auto">
            Later
          </Button>
          <Button 
            onClick={handleUpgrade} 
            disabled={loading}
            className="w-full sm:w-auto bg-primary text-primary-foreground hover:bg-primary/90 shadow-[0_0_20px_rgba(var(--primary),0.3)]"
          >
            {loading ? "Processing..." : "Upgrade to Pro"}
            <Zap className="ml-2 h-4 w-4" />
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
