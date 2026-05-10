package com.leximap.app.ui.components

import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.unit.dp
import com.leximap.app.ui.theme.NeuShadowBlue
import com.leximap.app.ui.theme.Secondary

@Composable
fun NeuButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    background: Color = Secondary,
    shadowColor: Color = NeuShadowBlue,
    borderColor: Color = Color.Transparent,
    content: @Composable () -> Unit,
) {
    val interactionSource = remember { MutableInteractionSource() }
    val pressed by interactionSource.collectIsPressedAsState()
    val offset = if (pressed) 0.dp else 4.dp

    Box(
        contentAlignment = Alignment.Center,
        modifier = modifier
            .drawBehind {
                val shadowOffsetPx = offset.toPx()
                drawRect(
                    color = shadowColor,
                    topLeft = androidx.compose.ui.geometry.Offset(shadowOffsetPx, shadowOffsetPx),
                    size = size,
                )
                drawRect(color = background)
            }
            .graphicsLayer {
                translationX = if (pressed) 4.dp.toPx() else 0f
                translationY = if (pressed) 4.dp.toPx() else 0f
            }
            .then(if (borderColor != Color.Transparent) Modifier.border(2.dp, borderColor) else Modifier)
            .clickable(interactionSource = interactionSource, indication = null, onClick = onClick)
            .padding(horizontal = 20.dp, vertical = 12.dp),
    ) {
        content()
    }
}
