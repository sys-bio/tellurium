import unittest
import matplotlib


class MyTestCase(unittest.TestCase):

    def setUp(self):
        # switch the backend of matplotlib, so plots can be tested
        self.backend = matplotlib.rcParams['backend']
        matplotlib.pyplot.switch_backend("Agg")

    def tearDown(self):
        matplotlib.pyplot.switch_backend(self.backend)

    def test_plot2DParameterScan(self):
        """Test plot2DParameterScan."""
        import tellurium as te
        from tellurium.analysis.parameterscan import ParameterScan2D
        r = te.loada("""
        model test
           J0: S1 -> S2; Vmax * (S1/(Km+S1))
            S1 = 10; S2 = 0;
            Vmax = 1; Km = 0.5;
        end
        """)
        s = r.simulate(0, 50, 101)
        # r.plot(s)

        import numpy as np
        p = ParameterScan2D(r,
                            p1='Vmax', p1Range=np.linspace(1, 10, num=5),
                            p2='Vmax', p2Range=np.linspace(0.1, 1.0, num=5),
                            start=0, end=50, points=101)
        p.plot2DParameterScan()

    def check_2D_panels(self, method):
        import tellurium as te
        import numpy as np
        import matplotlib.pyplot as plt
        antimony = """
        model test
           J0: S1 -> S2; Vmax * (S1/(Km+S1))
            S1 = 10; S2 = 0;
            Vmax = 1; Km = 0.5;
        end
        """
        vmaxs = [1, 4]
        kms = [0.1, 5, 20]
        plt.close('all')
        p = te.ParameterScan2D(te.loada(antimony), p1='Vmax', p1Range=vmaxs,
                               p2='Km', p2Range=kms, start=0, end=10, points=11)
        getattr(p, method)()
        panels = plt.gcf().axes

        r = te.loada(antimony)
        for i, vmax in enumerate(vmaxs):
            for j, km in enumerate(kms):
                r.reset()
                r['Vmax'], r['Km'] = vmax, km
                expected = r.simulate(0, 10, 11)
                shown = panels[i*len(kms) + j].lines[0].get_ydata()
                np.testing.assert_allclose(shown, expected[:, 1], atol=1e-6)

    def test_plot2DParameterScan_panels(self):
        """Each panel shows the run for its own parameters."""
        self.check_2D_panels('plot2DParameterScan')

    def test_plotMultiArray_panels(self):
        """Each panel shows the run for its own parameters."""
        self.check_2D_panels('plotMultiArray')

    def test_plotMultiArray_selection(self):
        import tellurium as te
        p = te.ParameterScan2D(te.loada(self.pathway), p1='k1', p1Range=[1, 2],
                               p2='k3', p2Range=[1, 2], start=0, end=5, points=6,
                               selection=['S1'])
        self.assertEqual(p.collect_plotMultiArray_result().shape, (4, 6, 2))

    pathway = """
        $Xo -> S1; vo;
        S1 -> S2; k1*S1 - k2*S2;
        S2 -> $X1; k3*S2;

        vo = 1
        k1 = 2; k2 = 0; k3 = 3;
    """

    def scan(self, **kwargs):
        import tellurium as te
        return te.ParameterScan(te.loada(self.pathway), endTime=6, numberOfPoints=10,
                                startValue=1, endValue=5, polyNumber=5, **kwargs)

    def test_plotArray_colors(self):
        import matplotlib.pyplot as plt
        plt.close('all')
        self.scan(color=['#ff0000', 'green']).plotArray()
        lines = plt.gca().lines
        self.assertEqual([l.get_color() for l in lines], ['#ff0000', 'green'])

    def test_plotPolyArray(self):
        self.scan(value='k1', selection=['S1']).plotPolyArray()

    def test_plotSurface(self):
        self.scan(independent=['time', 'k1'], dependent='S1').plotSurface()

    def test_createColorPoints(self):
        p = self.scan()
        p.createColorPoints()
        self.assertEqual(len(p.color), 5)

    def steady_state_scan(self, **kwargs):
        import tellurium as te
        return te.SteadyStateScan(te.loada(self.pathway), value='k3', startValue=2,
                                  endValue=3, numberOfPoints=5, selection=['S1', 'S2'],
                                  **kwargs)

    def test_steadyStateScan_range(self):
        """The scan covers startValue to endValue, both included."""
        import numpy as np
        result = self.steady_state_scan().steadyStateSim()
        k3 = np.linspace(2, 3, 5)
        np.testing.assert_allclose(result[:, 0], k3)
        np.testing.assert_allclose(result[:, 2], 1/k3, rtol=1e-6)

    def test_steadyStateScan_colors(self):
        import numpy as np
        import matplotlib.pyplot as plt
        plt.close('all')
        self.steady_state_scan(color=['red', 'blue']).plotArray()
        s1, s2 = plt.gca().lines
        np.testing.assert_allclose(s1.get_ydata(), 0.5, rtol=1e-6)
        np.testing.assert_allclose(s2.get_ydata(), 1/np.linspace(2, 3, 5), rtol=1e-6)
        self.assertEqual([s1.get_color(), s2.get_color()], ['red', 'blue'])


if __name__ == '__main__':
    unittest.main()
