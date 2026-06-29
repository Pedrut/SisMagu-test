import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { AppBar, Box, Button, Drawer, List, ListItemButton, ListItemIcon, ListItemText, Toolbar, Typography } from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import PeopleIcon from '@mui/icons-material/People';
import InventoryIcon from '@mui/icons-material/Inventory';
import ReceiptLongIcon from '@mui/icons-material/ReceiptLong';
import AccountBalanceWalletIcon from '@mui/icons-material/AccountBalanceWallet';
import LocalShippingIcon from '@mui/icons-material/LocalShipping';
import LogoutIcon from '@mui/icons-material/Logout';

const drawerWidth = 248;
const links = [
  { to: '/', label: 'Dashboard', icon: <DashboardIcon /> },
  { to: '/clientes', label: 'Clientes', icon: <PeopleIcon /> },
  { to: '/produtos', label: 'Produtos e estoque', icon: <InventoryIcon /> },
  { to: '/pedidos', label: 'Pedidos', icon: <ReceiptLongIcon /> },
  { to: '/financeiro', label: 'Financeiro', icon: <AccountBalanceWalletIcon /> },
  { to: '/cadastros', label: 'Fornecedores e entregas', icon: <LocalShippingIcon /> },
];

export function AppLayout() {
  const navigate = useNavigate();

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      <AppBar position="fixed" elevation={0} sx={{ zIndex: 1300, borderBottom: '1px solid #d9e2ec', bgcolor: '#ffffff', color: '#17212f' }}>
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 800 }}>
            SisMagu
          </Typography>
          <Button
            startIcon={<LogoutIcon />}
            onClick={() => {
              localStorage.removeItem('token');
              navigate('/login');
            }}
          >
            Sair
          </Button>
        </Toolbar>
      </AppBar>
      <Drawer variant="permanent" sx={{ width: drawerWidth, '& .MuiDrawer-paper': { width: drawerWidth, pt: 8, borderRight: '1px solid #d9e2ec' } }}>
        <List sx={{ px: 1 }}>
          {links.map((link) => (
            <ListItemButton key={link.to} component={NavLink} to={link.to} end={link.to === '/'} sx={{ borderRadius: 1, mb: 0.5, '&.active': { bgcolor: '#e7f5ff', color: '#1864ab' } }}>
              <ListItemIcon sx={{ minWidth: 38, color: 'inherit' }}>{link.icon}</ListItemIcon>
              <ListItemText primary={link.label} primaryTypographyProps={{ fontWeight: 700, fontSize: 14 }} />
            </ListItemButton>
          ))}
        </List>
      </Drawer>
      <Box component="main" sx={{ flex: 1, pt: 10, px: 3, pb: 4 }}>
        <Outlet />
      </Box>
    </Box>
  );
}
