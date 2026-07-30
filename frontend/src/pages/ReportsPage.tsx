import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Alert, Button, Stack, TextField, Typography } from "@mui/material";
import { generateReport } from "@/api/reportsApi";
import { useSessionStore } from "@/state/sessionStore";
import { SafeMarkdown } from "@/components/common/SafeMarkdown";

export function ReportsPage() {
  const activeDatasetId = useSessionStore((state) => state.activeDatasetId);
  const [question, setQuestion] = useState("");

  const mutation = useMutation({
    mutationFn: async () => {
      if (!activeDatasetId) {
        throw new Error("Upload a dataset first.");
      }
      return generateReport({ dataset_id: activeDatasetId, question, limit: 25 });
    },
  });

  return (
    <Stack spacing={2}>
      <Typography variant="h5">Reports</Typography>
      <TextField
        label="Question for report generation"
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        multiline
        minRows={2}
      />
      <Button variant="contained" onClick={() => mutation.mutate()} disabled={mutation.isPending || !question.trim()}>
        {mutation.isPending ? "Generating..." : "Generate Report"}
      </Button>
      {mutation.isError && <Alert severity="error">{(mutation.error as Error).message}</Alert>}
      {mutation.data && (
        <>
          <Typography variant="subtitle1">Executive Summary</Typography>
          <Alert severity="success">{mutation.data.report.executive_summary}</Alert>
          <Typography variant="subtitle1">Report Markdown</Typography>
          <SafeMarkdown markdown={mutation.data.report.markdown} />
        </>
      )}
    </Stack>
  );
}
