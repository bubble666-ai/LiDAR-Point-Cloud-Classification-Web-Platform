import { render, screen } from '@testing-library/react';
import PointCloudViewer from '../src/components/PointCloudViewer.jsx';

describe('PointCloudViewer', () => {
  it('indicates when there are no points to visualize', () => {
    render(<PointCloudViewer points={[]} />);
    expect(screen.getByText(/no points to visualize/i)).toBeInTheDocument();
  });

  it('renders a canvas container when points are provided', () => {
    const points = [
      { x: 1, y: 2, z: 3, classId: 0, className: 'Ground' },
      { x: -2, y: 0, z: 4, classId: 2, className: 'Building' },
    ];
    render(<PointCloudViewer points={points} />);
    expect(screen.getByTestId('point-cloud-canvas')).toBeInTheDocument();
  });
});
