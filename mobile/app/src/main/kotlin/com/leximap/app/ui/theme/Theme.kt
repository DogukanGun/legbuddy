package com.leximap.app.ui.theme

import android.app.Activity
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

private val LexiColorScheme = darkColorScheme(
    primary             = Secondary,
    onPrimary           = OnSecondary,
    primaryContainer    = SecondaryContainer,
    onPrimaryContainer  = OnSecondaryContainer,
    secondary           = Tertiary,
    onSecondary         = OnTertiary,
    secondaryContainer  = TertiaryContainer,
    onSecondaryContainer = OnTertiaryContainer,
    tertiary            = RiskMedium,
    error               = Error,
    onError             = OnError,
    errorContainer      = ErrorContainer,
    onErrorContainer    = OnErrorContainer,
    background          = Background,
    onBackground        = OnSurface,
    surface             = SurfaceContainer,
    onSurface           = OnSurface,
    onSurfaceVariant    = OnSurfaceVariant,
    surfaceVariant      = SurfaceContainerHigh,
    outline             = Outline,
    outlineVariant      = OutlineVariant,
    inverseSurface      = InverseSurface,
    inverseOnSurface    = InverseOnSurface,
    surfaceContainer            = SurfaceContainer,
    surfaceContainerHigh        = SurfaceContainerHigh,
    surfaceContainerHighest     = SurfaceContainerHighest,
    surfaceContainerLow         = SurfaceContainerLow,
    surfaceContainerLowest      = SurfaceContainerLowest,
)

@Composable
fun LexiMapTheme(content: @Composable () -> Unit) {
    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            window.statusBarColor = Background.toArgb()
            window.navigationBarColor = Background.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = false
            WindowCompat.getInsetsController(window, view).isAppearanceLightNavigationBars = false
        }
    }

    MaterialTheme(
        colorScheme = LexiColorScheme,
        typography  = LexiTypography,
        shapes      = LexiShapes,
        content     = content,
    )
}
