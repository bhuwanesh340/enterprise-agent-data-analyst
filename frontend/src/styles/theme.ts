import { createTheme } from "@mui/material/styles";
import { tokens } from "@/styles/tokens";

export const appTheme = createTheme({
  palette: {
    mode: "light",
    primary: { main: tokens.color.primary },
    secondary: { main: tokens.color.secondary },
    background: {
      default: tokens.color.background,
      paper: tokens.color.surface,
    },
    text: {
      primary: tokens.color.text,
    },
  },
  shape: {
    borderRadius: 10,
  },
  typography: {
    fontFamily: "'IBM Plex Sans', 'Segoe UI', sans-serif",
  },
});
