import { Alert, Stack, Typography } from "@mui/material";
import type { QueryResponse } from "@/api/types";

type ProvenancePanelProps = {
  response: QueryResponse | null;
};

export function ProvenancePanel({ response }: Readonly<ProvenancePanelProps>) {
  if (!response) {
    return null;
  }

  return (
    <Stack spacing={1}>
      <Typography variant="subtitle2">Explainability</Typography>
      <Alert severity="info">
        Plan explanation: {response.plan.explanation}. Confidence: {(response.plan.confidence * 100).toFixed(0)}%.
      </Alert>
      <Typography variant="body2" color="text.secondary">
        Provenance: dataset {response.dataset_id}, request {response.request_id ?? "n/a"}, intent {response.plan.intent}.
      </Typography>
    </Stack>
  );
}
