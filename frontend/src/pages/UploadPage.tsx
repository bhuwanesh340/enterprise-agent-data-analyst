import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Box, Button, Stack, TextField, Typography } from "@mui/material";
import { uploadDataset } from "@/api/uploadApi";
import { fetchSchemas } from "@/api/schemaApi";
import { useSessionStore } from "@/state/sessionStore";
import { UploadStatusPanel } from "@/features/upload/UploadStatusPanel";
import { SchemaExplorer } from "@/features/schema/SchemaExplorer";

export function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [label, setLabel] = useState("");
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [statusSeverity, setStatusSeverity] = useState<"success" | "error" | "info">("info");
  const [schema, setSchema] = useState<Awaited<ReturnType<typeof fetchSchemas>>["schemas"][number] | null>(null);
  const setActiveDatasetId = useSessionStore((state) => state.setActiveDatasetId);

  const mutation = useMutation({
    mutationFn: async () => {
      if (!file) {
        throw new Error("Select a file first.");
      }
      const upload = await uploadDataset(file, label || undefined);
      const schemaResponse = await fetchSchemas(upload.dataset.dataset_id);
      return { upload, schema: schemaResponse.schemas[0] ?? null };
    },
    onSuccess: ({ upload, schema }) => {
      setActiveDatasetId(upload.dataset.dataset_id);
      setSchema(schema);
      setStatusSeverity("success");
      setStatusMessage(`Uploaded ${upload.dataset.original_filename} successfully.`);
    },
    onError: (error: Error) => {
      setStatusSeverity("error");
      setStatusMessage(error.message);
    },
  });

  return (
    <Stack spacing={3}>
      <Typography variant="h5">Upload Dataset</Typography>
      <Box component="form" onSubmit={(event) => event.preventDefault()}>
        <Stack spacing={2}>
          <Button variant="outlined" component="label">
            {file ? `Selected: ${file.name}` : "Select CSV or Parquet file"}
            <input
              hidden
              type="file"
              accept=".csv,.parquet"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
          </Button>
          <TextField
            label="Dataset label (optional)"
            value={label}
            onChange={(event) => setLabel(event.target.value)}
          />
          <Button variant="contained" onClick={() => mutation.mutate()} disabled={mutation.isPending || !file}>
            {mutation.isPending ? "Uploading..." : "Upload"}
          </Button>
        </Stack>
      </Box>
      <UploadStatusPanel message={statusMessage} severity={statusSeverity} />
      <SchemaExplorer profile={schema} />
    </Stack>
  );
}
