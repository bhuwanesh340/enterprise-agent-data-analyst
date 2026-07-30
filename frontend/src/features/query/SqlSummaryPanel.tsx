import { Paper, Stack, Typography } from "@mui/material";
import type { QueryResponse } from "@/api/types";

type SqlSummaryPanelProps = {
  response: QueryResponse | null;
};

export function SqlSummaryPanel({ response }: Readonly<SqlSummaryPanelProps>) {
  if (!response) {
    return null;
  }

  return (
    <Paper variant="outlined" sx={{ p: 2 }}>
      <Stack spacing={1}>
        <Typography variant="subtitle2">Generated SQL</Typography>
        <Typography component="pre" sx={{ margin: 0, whiteSpace: "pre-wrap", fontFamily: "monospace" }}>
          {response.plan.sql}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Validation: {response.validation_status} ({response.validation_reason})
        </Typography>
      </Stack>
    </Paper>
  );
}
