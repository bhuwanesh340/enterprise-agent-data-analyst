import { useMemo, useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Alert, Button, Stack, TextField, Typography } from "@mui/material";
import { runQuery } from "@/api/queryApi";
import { useSessionStore } from "@/state/sessionStore";
import { WorkflowTimeline } from "@/features/query/WorkflowTimeline";
import { SqlSummaryPanel } from "@/features/query/SqlSummaryPanel";
import { ResultPreviewTable } from "@/features/query/ResultPreviewTable";
import { ProvenancePanel } from "@/features/query/ProvenancePanel";
import { useQueryKeyboardShortcuts } from "@/features/query/useQueryKeyboardShortcuts";

export function QueryPage() {
  const activeDatasetId = useSessionStore((state) => state.activeDatasetId);
  const setLastQuestion = useSessionStore((state) => state.setLastQuestion);
  const [question, setQuestion] = useState("");

  const mutation = useMutation({
    mutationFn: async () => {
      if (!activeDatasetId) {
        throw new Error("Upload a dataset first.");
      }
      return runQuery({ dataset_id: activeDatasetId, question, limit: 25 });
    },
    onSuccess: () => {
      setLastQuestion(question);
    },
  });

  const status = useMemo<"idle" | "running" | "completed" | "failed">(() => {
    if (mutation.isPending) {
      return "running";
    }
    if (mutation.isError) {
      return "failed";
    }
    if (mutation.data) {
      return "completed";
    }
    return "idle";
  }, [mutation.data, mutation.isError, mutation.isPending]);

  const run = () => {
    if (!question.trim()) {
      return;
    }
    mutation.mutate();
  };

  useQueryKeyboardShortcuts({ onRun: run });

  return (
    <Stack spacing={2}>
      <Typography variant="h5">Query Workspace</Typography>
      <WorkflowTimeline status={status} />
      {!activeDatasetId && <Alert severity="info">Start from Upload page to select a dataset.</Alert>}
      <TextField
        label="Ask a business question"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        multiline
        minRows={3}
      />
      <Button variant="contained" onClick={run} disabled={mutation.isPending || !question.trim()}>
        {mutation.isPending ? "Running..." : "Run Query (Ctrl+Enter)"}
      </Button>
      {mutation.isError && <Alert severity="error">{(mutation.error as Error).message}</Alert>}
      <SqlSummaryPanel response={mutation.data ?? null} />
      <ProvenancePanel response={mutation.data ?? null} />
      <ResultPreviewTable response={mutation.data ?? null} />
    </Stack>
  );
}
