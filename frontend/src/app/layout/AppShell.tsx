import type { PropsWithChildren } from "react";
import { Link as RouterLink, useLocation } from "react-router-dom";
import { AppBar, Box, Drawer, List, ListItemButton, ListItemText, Toolbar, Typography } from "@mui/material";

const drawerWidth = 240;

const navItems = [
  { label: "Upload", to: "/" },
  { label: "Query", to: "/query" },
  { label: "Reports", to: "/reports" },
  { label: "History", to: "/history" },
];

export function AppShell({ children }: PropsWithChildren) {
  const location = useLocation();

  return (
    <Box sx={{ display: "flex", minHeight: "100vh" }}>
      <AppBar position="fixed" sx={{ zIndex: 1201 }}>
        <Toolbar>
          <Typography variant="h6">Enterprise Agent Analytics</Typography>
        </Toolbar>
      </AppBar>
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: { width: drawerWidth, boxSizing: "border-box", mt: 8 },
        }}
      >
        <List>
          {navItems.map((item) => (
            <ListItemButton
              key={item.to}
              component={RouterLink}
              to={item.to}
              selected={location.pathname === item.to}
            >
              <ListItemText primary={item.label} />
            </ListItemButton>
          ))}
        </List>
      </Drawer>
      <Box component="main" sx={{ flexGrow: 1, p: 3, mt: 8, ml: `${drawerWidth}px` }}>
        {children}
      </Box>
    </Box>
  );
}
