import { Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from "@mui/material";
import type { QueryResponse } from "@/api/types";

type ResultPreviewTableProps = {
  response: QueryResponse | null;
};

function formatCellValue(value: unknown): string {
  if (value == null) {
    return "";
  }
  if (typeof value === "string") {
    return value;
  }
  if (typeof value === "number" || typeof value === "boolean" || typeof value === "bigint") {
    return `${value}`;
  }
  if (value instanceof Date) {
    return value.toISOString();
  }
  if (typeof value === "symbol") {
    return value.toString();
  }
  if (typeof value === "function") {
    return value.name || "[function]";
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return "";
}

export function ResultPreviewTable({ response }: Readonly<ResultPreviewTableProps>) {
  if (!response) {
    return <Typography color="text.secondary">Run a query to view results.</Typography>;
  }

  if (response.result.row_count === 0) {
    return <Typography color="text.secondary">No rows returned for this question.</Typography>;
  }

  return (
    <TableContainer component={Paper} variant="outlined">
      <Table size="small" aria-label="query result table">
        <TableHead>
          <TableRow>
            {response.result.columns.map((column) => (
              <TableCell key={column}>{column}</TableCell>
            ))}
          </TableRow>
        </TableHead>
        <TableBody>
          {response.result.rows.map((row) => {
            const rowKey = response.result.columns
              .map((column) => `${column}:${formatCellValue(row[column])}`)
              .join("|");
            return (
              <TableRow key={rowKey}>
                {response.result.columns.map((column) => (
                  <TableCell key={`${rowKey}-${column}`}>{formatCellValue(row[column])}</TableCell>
                ))}
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
