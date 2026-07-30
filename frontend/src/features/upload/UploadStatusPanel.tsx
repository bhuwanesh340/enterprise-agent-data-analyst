import { Alert } from "@mui/material";

type UploadStatusPanelProps = {
  message: string | null;
  severity: "success" | "error" | "info";
};

export function UploadStatusPanel({ message, severity }: Readonly<UploadStatusPanelProps>) {
  if (!message) {
    return null;
  }
  return <Alert severity={severity}>{message}</Alert>;
}
