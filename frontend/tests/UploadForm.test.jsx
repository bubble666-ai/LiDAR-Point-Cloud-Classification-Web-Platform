import { fireEvent, render, screen } from '@testing-library/react';
import UploadForm from '../src/components/UploadForm.jsx';

describe('UploadForm', () => {
  it('shows validation message when submitting without a file', () => {
    render(<UploadForm onUpload={jest.fn()} isLoading={false} />);
    const submitButton = screen.getByRole('button', { name: /upload/i });
    fireEvent.click(submitButton);
    expect(screen.getByText(/please choose a file/i)).toBeInTheDocument();
  });

  it('invokes onUpload when a file is selected and the form is submitted', () => {
    const onUpload = jest.fn();
    render(<UploadForm onUpload={onUpload} isLoading={false} />);

    const input = screen.getByLabelText(/select a lidar file/i);
    const file = new File(['data'], 'test.las', { type: 'application/octet-stream' });
    fireEvent.change(input, { target: { files: [file] } });

    fireEvent.click(screen.getByRole('button', { name: /classify/i }));
    expect(onUpload).toHaveBeenCalledWith(file);
  });
});
