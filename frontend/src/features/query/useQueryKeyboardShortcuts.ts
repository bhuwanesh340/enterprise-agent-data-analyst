import { useEffect } from "react";

type UseQueryKeyboardShortcutsArgs = {
  onRun: () => void;
};

export function useQueryKeyboardShortcuts({ onRun }: UseQueryKeyboardShortcutsArgs) {
  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
        event.preventDefault();
        onRun();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => {
      window.removeEventListener("keydown", onKeyDown);
    };
  }, [onRun]);
}
