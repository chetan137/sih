// components/VisualizationPanel.js
import React, { useState, useEffect } from "react";
import {
  Paper,
  Box,
  Typography,
  Button,
  ButtonGroup,
  Card,
  CardContent,
  CircularProgress,
  Alert,
  Tabs,
  Tab,
} from "@mui/material";
import {
  BarChart as BarChartIcon,
  PieChart as PieChartIcon,
  Timeline as TimelineIcon,
  Assessment as AssessmentIcon,
  Refresh as RefreshIcon,
} from "@mui/icons-material";
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
} from "recharts";

const VisualizationPanel = ({
  visualizationData,
  onVisualizationRequest,
  loading,
}) => {
  const [activeTab, setActiveTab] = useState(0);
  const [chartData, setChartData] = useState(null);
  const [chartConfig, setChartConfig] = useState(null);

  useEffect(() => {
    if (visualizationData) {
      processVisualizationData(visualizationData);
    }
  }, [visualizationData]);

  const processVisualizationData = (data) => {
    if (!data || !data.data) return;

    setChartConfig({
      type: data.type,
      layout: data.layout || {},
    });

    // Transform data based on chart type
    if (data.type === "pie" || data.type === "donut") {
      const transformedData = data.data.labels.map((label, index) => ({
        name: label,
        value: data.data.values[index],
        color: data.data.colors?.[index] || `hsl(${index * 45}, 70%, 50%)`,
      }));
      setChartData(transformedData);
    } else if (data.type === "bar") {
      const transformedData = data.data.x.map((label, index) => ({
        name: label,
        value: data.data.y[index],
        color: data.data.colors?.[index] || `hsl(${index * 45}, 70%, 50%)`,
      }));
      setChartData(transformedData);
    } else if (data.type === "line") {
      const transformedData = data.data.x.map((label, index) => ({
        name: label,
        value: data.data.y[index],
      }));
      setChartData(transformedData);
    }
  };

  const renderVisualization = () => {
    if (!chartData || !chartConfig) {
      return (
        <Box sx={{ textAlign: "center", py: 4 }}>
          <Typography variant="body2" color="textSecondary">
            No visualization data available
          </Typography>
          <Typography
            variant="caption"
            color="textSecondary"
            sx={{ mt: 1, display: "block" }}
          >
            Send a message to generate visualizations
          </Typography>
        </Box>
      );
    }

    const commonProps = {
      width: "100%",
      height: 300,
    };

    switch (chartConfig.type) {
      case "pie":
      case "donut":
        return (
          <ResponsiveContainer {...commonProps}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={chartConfig.type === "donut" ? 60 : 0}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
                label={({ name, value }) => `${name}: ${value}%`}
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip formatter={(value) => [`${value}%`, "Percentage"]} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        );

      case "bar":
        return (
          <ResponsiveContainer {...commonProps}>
            <BarChart
              data={chartData}
              margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="name"
                angle={-45}
                textAnchor="end"
                height={100}
                fontSize={12}
              />
              <YAxis />
              <Tooltip />
              <Bar dataKey="value" fill="#8884d8" radius={[4, 4, 0, 0]}>
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        );

      case "line":
        return (
          <ResponsiveContainer {...commonProps}>
            <LineChart
              data={chartData}
              margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Line
                type="monotone"
                dataKey="value"
                stroke="#8884d8"
                strokeWidth={2}
                dot={{ fill: "#8884d8", strokeWidth: 2, r: 4 }}
              />
            </LineChart>
          </ResponsiveContainer>
        );

      default:
        return (
          <Alert severity="info" sx={{ m: 2 }}>
            Unsupported chart type: {chartConfig.type}
          </Alert>
        );
    }
  };

  const visualizationTypes = [
    {
      id: "variable_analysis",
      label: "Variables",
      icon: <BarChartIcon />,
      description: "Analyze variable distribution",
    },
    {
      id: "quality_assessment",
      label: "Quality",
      icon: <AssessmentIcon />,
      description: "Data quality metrics",
    },
    {
      id: "file_analysis",
      label: "Files",
      icon: <PieChartIcon />,
      description: "File size analysis",
    },
    {
      id: "dimension_analysis",
      label: "Dimensions",
      icon: <TimelineIcon />,
      description: "Dimension sizes",
    },
  ];

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  const handleVisualizationRequest = (chartType, dataType) => {
    onVisualizationRequest(chartType, dataType);
  };

  return (
    <Paper sx={{ height: "70vh", display: "flex", flexDirection: "column" }}>
      {/* Header */}
      <Box
        sx={{
          p: 2,
          borderBottom: 1,
          borderColor: "divider",
          bgcolor: "secondary.light",
          color: "secondary.contrastText",
        }}
      >
        <Typography variant="h6" gutterBottom>
          Data Visualizations
        </Typography>
        <Typography variant="body2" sx={{ opacity: 0.9 }}>
          Interactive charts and analysis
        </Typography>
      </Box>

      {/* Tabs for different visualization categories */}
      <Box sx={{ borderBottom: 1, borderColor: "divider" }}>
        <Tabs
          value={activeTab}
          onChange={handleTabChange}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab label="Current" />
          <Tab label="Gallery" />
          <Tab label="Custom" />
        </Tabs>
      </Box>

      {/* Content Area */}
      <Box sx={{ flex: 1, overflow: "auto" }}>
        {activeTab === 0 && (
          // Current Visualization Tab
          <Box>
            {/* Chart Display */}
            <Box sx={{ p: 2 }}>
              {chartConfig?.layout?.title && (
                <Typography variant="h6" gutterBottom align="center">
                  {chartConfig.layout.title}
                </Typography>
              )}

              {loading ? (
                <Box
                  sx={{
                    display: "flex",
                    justifyContent: "center",
                    alignItems: "center",
                    height: 300,
                  }}
                >
                  <CircularProgress />
                </Box>
              ) : (
                renderVisualization()
              )}
            </Box>

            {/* Chart Info */}
            {chartData && (
              <Card sx={{ m: 2, bgcolor: "grey.50" }}>
                <CardContent sx={{ p: 2, "&:last-child": { pb: 2 } }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Chart Information
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    Type: {chartConfig?.type?.toUpperCase() || "Unknown"}
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    Data Points: {chartData.length}
                  </Typography>
                  {chartConfig?.type === "pie" && (
                    <Typography variant="body2" color="textSecondary">
                      Total:{" "}
                      {chartData
                        .reduce((sum, item) => sum + item.value, 0)
                        .toFixed(1)}
                      %
                    </Typography>
                  )}
                </CardContent>
              </Card>
            )}
          </Box>
        )}

        {activeTab === 1 && (
          // Gallery Tab
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Visualization Gallery
            </Typography>
            <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
              {visualizationTypes.map((viz, index) => (
                <Card
                  key={viz.id}
                  sx={{ cursor: "pointer" }}
                  onClick={() =>
                    handleVisualizationRequest(viz.id, viz.id.split("_")[0])
                  }
                >
                  <CardContent sx={{ p: 2, "&:last-child": { pb: 2 } }}>
                    <Box sx={{ display: "flex", alignItems: "center", gap: 2 }}>
                      <Box sx={{ color: "primary.main" }}>{viz.icon}</Box>
                      <Box sx={{ flex: 1 }}>
                        <Typography variant="subtitle1" fontWeight="bold">
                          {viz.label}
                        </Typography>
                        <Typography variant="body2" color="textSecondary">
                          {viz.description}
                        </Typography>
                      </Box>
                    </Box>
                  </CardContent>
                </Card>
              ))}
            </Box>
          </Box>
        )}

        {activeTab === 2 && (
          // Custom Visualizations Tab
          <Box sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Custom Visualizations
            </Typography>
            <Typography variant="body2" color="textSecondary" paragraph>
              Create custom charts by asking specific questions in the chat.
            </Typography>

            <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
              <Card sx={{ bgcolor: "info.light", color: "info.contrastText" }}>
                <CardContent sx={{ p: 2 }}>
                  <Typography variant="subtitle2" gutterBottom>
                    Pro Tips:
                  </Typography>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    • Ask "Show me temperature distribution over time"
                  </Typography>
                  <Typography variant="body2" sx={{ mb: 1 }}>
                    • Request "Compare data quality across files"
                  </Typography>
                  <Typography variant="body2">
                    • Try "Visualize missing data patterns"
                  </Typography>
                </CardContent>
              </Card>

              <ButtonGroup orientation="vertical" fullWidth>
                <Button
                  onClick={() =>
                    handleVisualizationRequest("quality_assessment", "quality")
                  }
                >
                  Quality Overview
                </Button>
                <Button
                  onClick={() =>
                    handleVisualizationRequest("variable_analysis", "variables")
                  }
                >
                  Variable Distribution
                </Button>
                <Button
                  onClick={() =>
                    handleVisualizationRequest("file_analysis", "files")
                  }
                >
                  File Comparison
                </Button>
              </ButtonGroup>
            </Box>
          </Box>
        )}
      </Box>

      {/* Footer Actions */}
      <Box
        sx={{ p: 2, borderTop: 1, borderColor: "divider", bgcolor: "grey.50" }}
      >
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <Typography variant="caption" color="textSecondary">
            {chartData
              ? `Showing ${chartData.length} data points`
              : "No data loaded"}
          </Typography>
          <Button
            startIcon={<RefreshIcon />}
            size="small"
            onClick={() => window.location.reload()}
            disabled={loading}
          >
            Refresh
          </Button>
        </Box>
      </Box>
    </Paper>
  );
};

export default VisualizationPanel;

