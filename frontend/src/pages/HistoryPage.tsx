import { useQuery } from "@tanstack/react-query";
import { Alert, Accordion, AccordionDetails, AccordionSummary, Stack, Typography } from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import { fetchHistory } from "@/api/historyApi";

export function HistoryPage() {
  const historyQuery = useQuery({
    queryKey: ["history"],
    queryFn: () => fetchHistory(),
  });

  return (
    <Stack spacing={2}>
      <Typography variant="h5">History and Audit</Typography>
      {historyQuery.isLoading && <Typography>Loading history...</Typography>}
      {historyQuery.isError && <Alert severity="error">{(historyQuery.error as Error).message}</Alert>}
      {historyQuery.data?.entries.map((entry) => (
        <Accordion key={entry.conversation.request_id}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Typography>{entry.conversation.question}</Typography>
          </AccordionSummary>
          <AccordionDetails>
            <Stack spacing={1}>
              <Typography variant="body2">Status: {entry.conversation.status}</Typography>
              <Typography variant="body2">Request ID: {entry.conversation.request_id}</Typography>
              <Typography variant="body2">Rows: {entry.conversation.result_row_count}</Typography>
              <Typography component="pre" sx={{ whiteSpace: "pre-wrap", margin: 0 }}>
                {entry.conversation.query_sql}
              </Typography>
            </Stack>
          </AccordionDetails>
        </Accordion>
      ))}
    </Stack>
  );
}
