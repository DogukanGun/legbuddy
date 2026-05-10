package com.leximap.app.ui.navigation

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Chat
import androidx.compose.material.icons.filled.DocumentScanner
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Hub
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.Background
import com.leximap.app.ui.theme.OnSurfaceVariant
import com.leximap.app.ui.theme.Secondary

private data class NavItem(val screen: Screen, val label: String, val icon: ImageVector)

private val navItems = listOf(
    NavItem(Screen.Dashboard, "Dashboard", Icons.Filled.Home),
    NavItem(Screen.Graph,     "Graph",     Icons.Filled.Hub),
    NavItem(Screen.Scan,      "Scan",      Icons.Filled.DocumentScanner),
    NavItem(Screen.Chat,      "Chat",      Icons.Filled.Chat),
)

@Composable
fun BottomNavBar(currentRoute: String?, onNavigate: (Screen) -> Unit) {
    NavigationBar(
        containerColor = Background,
        tonalElevation = 0.dp,
    ) {
        navItems.forEach { item ->
            val baseRoute = item.screen.route.substringBefore("/")
            val selected = currentRoute?.startsWith(baseRoute) == true
            NavigationBarItem(
                selected = selected,
                onClick = { onNavigate(item.screen) },
                icon = { Icon(item.icon, contentDescription = item.label) },
                label = { Text(item.label, style = MaterialTheme.typography.labelSmall) },
                colors = NavigationBarItemDefaults.colors(
                    selectedIconColor   = Secondary,
                    selectedTextColor   = Secondary,
                    unselectedIconColor = OnSurfaceVariant,
                    unselectedTextColor = OnSurfaceVariant,
                    indicatorColor      = Color.Transparent,
                ),
            )
        }
    }
}
