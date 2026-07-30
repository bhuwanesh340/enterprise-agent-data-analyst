import { create } from "zustand";

type PreferencesState = {
  tablePageSize: number;
  setTablePageSize: (pageSize: number) => void;
};

export const usePreferencesStore = create<PreferencesState>((set) => ({
  tablePageSize: 10,
  setTablePageSize: (tablePageSize) => set({ tablePageSize }),
}));
