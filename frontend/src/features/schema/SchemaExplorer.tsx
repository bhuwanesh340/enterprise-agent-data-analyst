import { Paper, Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Typography } from "@mui/material";
import type { SchemaProfile } from "@/api/types";

type SchemaExplorerProps = {
  profile: SchemaProfile | null;
};

export function SchemaExplorer({ profile }: Readonly<SchemaExplorerProps>) {
  if (!profile) {
    return <Typography color="text.secondary">No schema loaded yet.</Typography>;
  }

  return (
    <TableContainer component={Paper} variant="outlined">
      <Table size="small" aria-label="schema columns table">
        <TableHead>
          <TableRow>
            <TableCell>Column</TableCell>
            <TableCell>Data Type</TableCell>
            <TableCell>Nullable</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {profile.columns.map((column) => (
            <TableRow key={column.name}>
              <TableCell>{column.name}</TableCell>
              <TableCell>{column.data_type}</TableCell>
              <TableCell>{column.nullable ? "Yes" : "No"}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
