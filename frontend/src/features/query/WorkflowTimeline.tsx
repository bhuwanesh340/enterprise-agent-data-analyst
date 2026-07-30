import { Chip, Stack, Typography } from "@mui/material";

type WorkflowTimelineProps = {
  status: "idle" | "running" | "completed" | "failed";
};

function getStatusColor(status: WorkflowTimelineProps["status"]): "success" | "error" | "warning" | "default" {
  if (status === "completed") {
    return "success";
  }
  if (status === "failed") {
    return "error";
  }
  if (status === "running") {
    return "warning";
  }
  return "default";
}

export function WorkflowTimeline({ status }: Readonly<WorkflowTimelineProps>) {
  return (
    <Stack direction="row" spacing={1} alignItems="center">
      <Typography variant="body2" color="text.secondary">
        Workflow status:
      </Typography>
      <Chip
        size="small"
        color={getStatusColor(status)}
        label={status.toUpperCase()}
      />
    </Stack>
  );
}
