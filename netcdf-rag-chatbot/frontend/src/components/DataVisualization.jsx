import { useEffect, useRef } from 'react';
import { Box, Paper, Typography } from '@mui/material';
import { styled } from '@mui/material/styles';
import Plot from 'react-plotly.js';

const VisualizationContainer = styled(Paper)(({ theme }) => ({
    padding: theme.spacing(2),
    marginBottom: theme.spacing(2),
    width: '100%'
}));

export function DataVisualization({ data, type = 'line', title }) {
    const plotRef = useRef(null);

    useEffect(() => {
        const handleResize = () => {
            if (plotRef.current) {
                window.dispatchEvent(new Event('resize'));
            }
        };

        window.addEventListener('resize', handleResize);
        return () => window.removeEventListener('resize', handleResize);
    }, []);

    const getPlotData = () => {
        if (!data) return [];

        switch (type) {
            case 'line':
                return [{
                    x: data.x || data.data?.x,
                    y: data.y || data.data?.y,
                    type: 'scatter',
                    mode: 'lines+markers',
                    name: data.name || '',
                    marker: { color: data.color || '#1976d2' }
                }];
            case 'scatter':
                return [{
                    x: data.x || data.data?.x,
                    y: data.y || data.data?.y,
                    type: 'scatter',
                    mode: 'markers',
                    name: data.name || '',
                    marker: { color: data.color || '#1976d2' }
                }];
            case 'bar':
                return [{
                    x: data.x || data.data?.x,
                    y: data.y || data.data?.y,
                    type: 'bar',
                    name: data.name || '',
                    marker: { color: data.color || '#1976d2' }
                }];
            case 'heatmap':
                return [{
                    z: data.z || data.data?.z,
                    type: 'heatmap',
                    colorscale: data.colorscale || 'Viridis',
                    name: data.name || ''
                }];
            case 'contour':
                return [{
                    z: data.z || data.data?.z,
                    type: 'contour',
                    colorscale: data.colorscale || 'Viridis',
                    name: data.name || ''
                }];
            default:
                return [];
        }
    };

    const layout = {
        title: title || data.title,
        autosize: true,
        margin: { l: 50, r: 50, t: 50, b: 50 },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { color: '#333' },
        xaxis: data.xaxis || {},
        yaxis: data.yaxis || {}
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        displaylogo: false,
        modeBarButtonsToRemove: ['lasso2d', 'select2d']
    };

    return (
        <VisualizationContainer elevation={2}>
            {title && (
                <Typography variant="h6" gutterBottom>
                    {title}
                </Typography>
            )}
            <Box sx={{ width: '100%', height: '400px' }}>
                <Plot
                    ref={plotRef}
                    data={getPlotData()}
                    layout={layout}
                    config={config}
                    useResizeHandler
                    style={{ width: '100%', height: '100%' }}
                />
            </Box>
        </VisualizationContainer>
    );
}
