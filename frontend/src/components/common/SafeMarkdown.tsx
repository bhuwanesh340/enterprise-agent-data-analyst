import { Paper, Typography } from "@mui/material";

type SafeMarkdownProps = {
  markdown: string;
};

export function SafeMarkdown({ markdown }: Readonly<SafeMarkdownProps>) {
  return (
    <Paper variant="outlined" sx={{ p: 2, whiteSpace: "pre-wrap" }}>
      <Typography component="pre" sx={{ margin: 0, fontFamily: "inherit", whiteSpace: "pre-wrap" }}>
        {markdown}
      </Typography>
    </Paper>
  );
}
