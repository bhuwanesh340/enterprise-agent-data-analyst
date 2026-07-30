import { create } from "zustand";

type SessionState = {
  activeDatasetId: string | null;
  lastQuestion: string;
  setActiveDatasetId: (datasetId: string | null) => void;
  setLastQuestion: (question: string) => void;
};

export const useSessionStore = create<SessionState>((set) => ({
  activeDatasetId: null,
  lastQuestion: "",
  setActiveDatasetId: (activeDatasetId) => set({ activeDatasetId }),
  setLastQuestion: (lastQuestion) => set({ lastQuestion }),
}));
